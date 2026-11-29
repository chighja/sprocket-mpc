// Sprocket.cpp - a mono/poly 3-oscillator synth with a ladder filter, for the MPC.
//
// SPDX-License-Identifier: MIT
//
// Sprocket is a classic "three oscillators into a ladder filter" analogue-style synth:
//
//   osc1 + osc2 + osc3 + noise -> mixer (Drive overloads it) -> 4-pole ladder low-pass
//   (cutoff + contour envelope + key track + LFO + mod wheel, Emphasis = resonance)
//   -> amp ADSR * velocity -> sum of voices -> Volume -> soft clip -> both outputs.
//
// MODE switches the whole instrument between
//   Mono: one voice, last/low/high note priority, Glide, Legato (no envelope retrigger
//         while keys overlap), and
//   Poly: 8 voices with oldest-first voice stealing.
//
// Presets: the 8 built-in programs can be changed from the MPC's preset browser, by a MIDI
// Program Change on the track (the MPC delivers it to the plugin as plain MIDI), or by
// MIDI CC 3 (value = program number, 0..7) for setups where Program Change does not arrive.
//
// Markers used below: [P] parameters, [V] voices, [M] mono logic, [R] render path.

#include <cstring>
#include "mpc_plugin.h"
#include "dsp/math.h"
#include "dsp/oscillator.h"
#include "dsp/adsr.h"
#include "dsp/lfo.h"
#include "dsp/smoother.h"
#include "dsp/voice.h"
#include "dsp/midi_cc.h"
#include "dsp/noise.h"
#include "dsp/biquad.h"
#include "dsp/delay_line.h"
#include "dsp/tempo.h"

using namespace mpc::dsp;

namespace {

// ---------------------------------------------------------------------------
// 4-pole ladder low-pass, zero-delay-feedback (trapezoidal) form with a soft-saturated
// feedback sum. Resonance (k) up to ~4.1 self-oscillates; the tanh keeps it bounded.
// ---------------------------------------------------------------------------
class Ladder
{
public:
    void setSampleRate(double sr) { sr_ = (float)sr; }
    void reset() { s_[0] = s_[1] = s_[2] = s_[3] = 0.0f; }

    // Control rate: hz = cutoff, res01 = 0..1 (self-oscillation at 1).
    void set(float hz, float res01)
    {
        hz = clamp(hz, 20.0f, sr_ * 0.45f);
        const float g = std::tan(kPi * hz / sr_);
        G_ = g / (1.0f + g);
        b_ = 1.0f - G_;
        G2_ = G_ * G_; G3_ = G2_ * G_; G4_ = G2_ * G2_;
        k_ = clamp(res01, 0.0f, 1.0f) * 4.1f;
        invDen_ = 1.0f / (1.0f + k_ * G4_);
        comp_ = 1.0f + 0.25f * k_;   // gives back some of the bass that resonance steals
    }

    float process(float x)
    {
        // Solve the delay-free loop for the 4th stage output using the linear model,
        // then saturate the loop input and run the four one-pole stages for real.
        const float S = b_ * (G3_ * s_[0] + G2_ * s_[1] + G_ * s_[2] + s_[3]);
        const float y4lin = (G4_ * x + S) * invDen_;
        const float u = fastTanh(x - k_ * y4lin);

        const float v1 = (u - s_[0]) * G_;  const float y1 = v1 + s_[0]; s_[0] = y1 + v1;
        const float v2 = (y1 - s_[1]) * G_; const float y2 = v2 + s_[1]; s_[1] = y2 + v2;
        const float v3 = (y2 - s_[2]) * G_; const float y3 = v3 + s_[2]; s_[2] = y3 + v3;
        const float v4 = (y3 - s_[3]) * G_; const float y4 = v4 + s_[3]; s_[3] = y4 + v4;
        return y4 * comp_;
    }

private:
    float sr_ = 44100.0f;
    float s_[4] = {0, 0, 0, 0};
    float G_ = 0.1f, b_ = 0.9f, G2_ = 0.01f, G3_ = 0.001f, G4_ = 0.0001f, k_ = 0.0f, invDen_ = 1.0f, comp_ = 1.0f;
};

constexpr int kPresetCC = 3;     // CC 3 = select program 0..71 (fallback for Program Change)


// Glide knob is 0..10; time grows roughly with the square of the knob (4 is about 0.2 s, 10 about 1.5 s).
static inline float glideKnobToMs(float g) { return g <= 0.0f ? 0.0f : 1500.0f * std::pow(g * 0.1f, 2.2f); }

} // namespace

class Sprocket : public mpc::Plugin
{
public:
    // [P] One enum entry per parameter, in the order they are added below. NEVER reorder:
    // saved projects store parameters by id, but the host's automation uses the index.
    enum Params
    {
        kVolume, kMode, kGlide, kLegato, kMonoPrio, kBendRange,
        kOsc1Range, kOsc1Wave, kOsc1Tune, kOsc1Level,
        kOsc2Range, kOsc2Wave, kOsc2Tune, kOsc2Level,
        kOsc3Range, kOsc3Wave, kOsc3Tune, kOsc3Level,
        kNoise, kDrive, kVelSens,
        kCutoff, kEmphasis, kContour, kKeyTrack,
        kFAttack, kFDecay, kFSustain, kFRelease,
        kAAttack, kADecay, kASustain, kARelease,
        kLfoShape, kLfoRate, kLfoPitch, kLfoFilter, kWheelPitch, kWheelFilter,
        // Master effects (v1.1): EQ -> Chorus -> Delay. These are global, so programs never touch them.
        kEqOn, kEqLowFreq, kEqLowGain, kEqMidFreq, kEqMidQ, kEqMidGain, kEqHighFreq, kEqHighGain, kEqOutput,
        kChOn, kChSpeed, kChDepth, kChSpread, kChIntensity, kChMix,
        kDlOn, kDlTime, kDlSync, kDlDiv, kDlRatio, kDlHpf, kDlWidth, kDlFeedback, kDlDamp, kDlReso, kDlResoFreq, kDlMix,
        // Phaser (v1.2), sits between the EQ and the chorus
        kPhOn, kPhRate, kPhDepth, kPhCenter, kPhFeedback, kPhStages, kPhMix,
        kNumParams
    };

    static mpc::PluginInfo makeInfo()
    {
        mpc::PluginInfo i;
        i.name = "Sprocket";
        i.vendor = "BIG1990";
        i.uniqueId = MPC_FOURCC('B', 'W', 'm', 'W');   // must match "uid" in plugin.json
        i.version = 1200;
        i.isInstrument = true;
        i.numInputs = 0;
        i.numOutputs = 2;
        return i;
    }

    Sprocket() : mpc::Plugin(makeInfo())
    {
        using namespace mpc;
        const std::vector<std::string> ranges = {"32'", "16'", "8'", "4'", "2'"};
        const std::vector<std::string> waves = {"Tri", "Saw", "Square", "Wide", "Narrow"};

        // VOICE page
        addParam(floatParam("vol",      "Volume",      -40.0f, 6.0f, -3.0f, "dB", 1));     // param 0: harmless master volume
        addParam(choiceParam("mode",    "Mode",        {"Mono", "Poly"}, 0));
        addParam(floatParam("glide",    "Glide",       0.0f, 10.0f, 0.0f, "", 1));
        addParam(boolParam ("legato",   "Legato",      true));
        addParam(choiceParam("prio",    "Mono Prio",   {"Last", "Low", "High"}, 0));
        addParam(intParam  ("bend",     "Bend Range",  0, 12, 2, "st"));
        // OSC page
        addParam(choiceParam("o1range", "Osc1 Range",  ranges, 2));
        addParam(choiceParam("o1wave",  "Osc1 Wave",   waves, 1));
        addParam(floatParam ("o1tune",  "Osc1 Tune",   -700.0f, 700.0f, 0.0f, "ct", 0));
        addParam(floatParam ("o1lvl",   "Osc1 Level",  0.0f, 100.0f, 100.0f, "%", 0));
        addParam(choiceParam("o2range", "Osc2 Range",  ranges, 2));
        addParam(choiceParam("o2wave",  "Osc2 Wave",   waves, 1));
        addParam(floatParam ("o2tune",  "Osc2 Tune",   -700.0f, 700.0f, 0.0f, "ct", 0));
        addParam(floatParam ("o2lvl",   "Osc2 Level",  0.0f, 100.0f, 70.0f, "%", 0));
        addParam(choiceParam("o3range", "Osc3 Range",  ranges, 2));
        addParam(choiceParam("o3wave",  "Osc3 Wave",   waves, 1));
        addParam(floatParam ("o3tune",  "Osc3 Tune",   -700.0f, 700.0f, 0.0f, "ct", 0));
        addParam(floatParam ("o3lvl",   "Osc3 Level",  0.0f, 100.0f, 0.0f, "%", 0));
        addParam(floatParam ("noise",   "Noise",       0.0f, 100.0f, 0.0f, "%", 0));
        addParam(floatParam ("drive",   "Drive",       0.0f, 100.0f, 0.0f, "%", 0));
        addParam(floatParam ("velsens", "Velocity",    0.0f, 100.0f, 30.0f, "%", 0));
        // FILTER page
        addParam(logParam   ("cutoff",  "Cutoff",      20.0f, 18000.0f, 1500.0f, "Hz", 0));
        addParam(floatParam ("emph",    "Emphasis",    0.0f, 100.0f, 25.0f, "%", 0));
        addParam(floatParam ("contour", "Contour",     -100.0f, 100.0f, 50.0f, "%", 0));
        addParam(floatParam ("keytrk",  "Key Track",   0.0f, 100.0f, 33.0f, "%", 0));
        addParam(logParam   ("fatk",    "Filt Attack", 1.0f, 5000.0f, 5.0f, "ms", 0));
        addParam(logParam   ("fdec",    "Filt Decay",  1.0f, 5000.0f, 350.0f, "ms", 0));
        addParam(floatParam ("fsus",    "Filt Sustain",0.0f, 100.0f, 25.0f, "%", 0));
        addParam(logParam   ("frel",    "Filt Release",1.0f, 5000.0f, 250.0f, "ms", 0));
        addParam(logParam   ("aatk",    "Amp Attack",  1.0f, 5000.0f, 3.0f, "ms", 0));
        addParam(logParam   ("adec",    "Amp Decay",   1.0f, 5000.0f, 300.0f, "ms", 0));
        addParam(floatParam ("asus",    "Amp Sustain", 0.0f, 100.0f, 80.0f, "%", 0));
        addParam(logParam   ("arel",    "Amp Release", 1.0f, 5000.0f, 150.0f, "ms", 0));
        // MOD page
        addParam(choiceParam("lfoshp",  "LFO Shape",   {"Tri", "Saw", "Square", "S&H"}, 0));
        addParam(logParam   ("lforate", "LFO Rate",    0.1f, 30.0f, 5.0f, "Hz", 2));
        addParam(floatParam ("lfopit",  "LFO>Pitch",   0.0f, 12.0f, 0.0f, "st", 2, 0.5f));
        addParam(floatParam ("lfoflt",  "LFO>Filter",  0.0f, 100.0f, 0.0f, "%", 0));
        addParam(floatParam ("whlpit",  "Wheel>Pitch", 0.0f, 12.0f, 0.5f, "st", 2, 0.5f));
        addParam(floatParam ("whlflt",  "Wheel>Filter",0.0f, 100.0f, 0.0f, "%", 0));

        // EFFECTS (all start Off, so the sound is unchanged until you switch one on)
        addParam(boolParam ("eqon",   "EQ On",          false));
        addParam(logParam  ("eqlf",   "EQ Low Freq",    20.0f, 1000.0f, 200.0f, "Hz", 0));
        addParam(floatParam("eqlg",   "EQ Low Gain",    -15.0f, 15.0f, 0.0f, "dB", 1));
        addParam(logParam  ("eqmf",   "EQ Mid Freq",    40.0f, 16000.0f, 1000.0f, "Hz", 0));
        addParam(logParam  ("eqmq",   "EQ Mid Q",       0.5f, 10.0f, 1.0f, "", 2));
        addParam(floatParam("eqmg",   "EQ Mid Gain",    -15.0f, 15.0f, 0.0f, "dB", 1));
        addParam(logParam  ("eqhf",   "EQ High Freq",   2000.0f, 20000.0f, 6000.0f, "Hz", 0));
        addParam(floatParam("eqhg",   "EQ High Gain",   -15.0f, 15.0f, 0.0f, "dB", 1));
        addParam(floatParam("eqout",  "EQ Output",      -20.0f, 20.0f, 0.0f, "dB", 1));
        addParam(boolParam ("chon",   "Chorus On",      false));
        addParam(logParam  ("chspd",  "Chorus Speed",   0.1f, 1.0f, 0.4f, "Hz", 2));
        addParam(floatParam("chdep",  "Chorus Depth",   0.0f, 100.0f, 50.0f, "%", 0));
        addParam(floatParam("chspr",  "Chorus Spread",  0.0f, 100.0f, 60.0f, "%", 0));
        addParam(floatParam("chint",  "Chorus Intensity", 0.0f, 100.0f, 35.0f, "%", 0));
        addParam(floatParam("chmix",  "Chorus Mix",     0.0f, 100.0f, 50.0f, "%", 0));
        addParam(boolParam ("dlon",   "Delay On",       false));
        addParam(logParam  ("dltime", "Delay Time",     1.0f, 2000.0f, 350.0f, "ms", 0));
        addParam(boolParam ("dlsync", "Delay Sync",     false));
        addParam(choiceParam("dldiv", "Delay Division", divisionNames(), kDivisionEighth));
        addParam(floatParam("dlratio","Delay Ratio",    -50.0f, 50.0f, 0.0f, "%", 0));
        addParam(logParam  ("dlhpf",  "Delay HPF",      20.0f, 1000.0f, 100.0f, "Hz", 0));
        addParam(floatParam("dlwid",  "Delay Width",    0.0f, 100.0f, 50.0f, "%", 0));
        addParam(floatParam("dlfb",   "Delay Feedback", 0.0f, 100.0f, 35.0f, "%", 0));
        addParam(logParam  ("dldamp", "Delay Damp",     1000.0f, 20000.0f, 8000.0f, "Hz", 0));
        addParam(floatParam("dlreso", "Delay Reso",     0.0f, 100.0f, 0.0f, "%", 0));
        addParam(logParam  ("dlrf",   "Delay Reso Freq",100.0f, 10000.0f, 1000.0f, "Hz", 0));
        addParam(floatParam("dlmix",  "Delay Mix",      0.0f, 100.0f, 30.0f, "%", 0));

        addParam(boolParam ("phon",   "Phaser On",      false));
        addParam(logParam  ("phrate", "Phaser Rate",    0.05f, 5.0f, 0.5f, "Hz", 2));
        addParam(floatParam("phdep",  "Phaser Depth",   0.0f, 100.0f, 70.0f, "%", 0));
        addParam(logParam  ("phctr",  "Phaser Center",  100.0f, 5000.0f, 800.0f, "Hz", 0));
        addParam(floatParam("phfb",   "Phaser Feedback",-90.0f, 90.0f, 40.0f, "%", 0));
        addParam(choiceParam("phstg", "Phaser Stages",  {"2", "4", "6", "8", "12"}, 1));
        addParam(floatParam("phmix",  "Phaser Mix",     0.0f, 100.0f, 50.0f, "%", 0));

        if (numParams() != kNumParams) mpc::log("Sprocket: parameter count mismatch (%d vs %d)", numParams(), (int)kNumParams);

        // Built-in programs (72 in six banks of 12): start from the defaults, override values.
        // Generated from presets_spec.py by gen_presets.py; program number = bank * 12 + slot.
        auto program = [this](const char* name, std::initializer_list<std::pair<int, float>> overrides)
        {
            std::vector<float> v((size_t)numParams());
            for (int i = 0; i < numParams(); ++i) v[(size_t)i] = param(i).def;
            for (const auto& o : overrides) v[(size_t)o.first] = o.second;
            addProgram(name, std::move(v));
        };
#include "presets.inc"
    }

    // ----- lifecycle --------------------------------------------------------
    void prepare(double sampleRate, int /*maxBlockSize*/) override
    {
        for (auto& v : voices_)
        {
            for (auto& o : v.osc) o.setSampleRate(sampleRate);
            v.filter.setSampleRate(sampleRate);
            v.ampEnv.setSampleRate(sampleRate); v.filtEnv.setSampleRate(sampleRate);
        }
        lfo_.setSampleRate(sampleRate);
        controllers_.prepare(sampleRate, 10.0f);
        volume_.setTime(10.0f, sampleRate);
        volume_.snap(dbToGain(get(kVolume)));
        prepareFx(sampleRate);
    }

    void reset() override
    {
        // Called on resume and after every state load.
        for (auto& v : voices_) { v.ampEnv.reset(); v.filtEnv.reset(); v.filter.reset(); v.note = -1; }
        alloc_.reset();
        stackN_ = 0; gateOn_ = false; sustainDown_ = false;
        lfo_.reset();
        controllers_.reset();
        volume_.snap(dbToGain(get(kVolume)));
        lastMode_ = getInt(kMode);
        resetFx();
    }

    // ----- audio ------------------------------------------------------------
    void process(mpc::ProcessContext& ctx) override
    {
        ctx_ = &ctx;
        updateBlockSettings(ctx);

        // Split the block at MIDI event offsets so notes start on the right sample.
        int pos = 0;
        for (int e = 0; e < ctx.numMidiEvents; ++e)
        {
            const mpc::MidiEvent& ev = ctx.midi[e];
            if (ev.sampleOffset > pos) { render(ctx, pos, ev.sampleOffset); pos = ev.sampleOffset; }
            handleMidi(ev);
        }
        render(ctx, pos, ctx.numFrames);

        float* L = ctx.outputs[0];
        float* R = ctx.numOutputs > 1 ? ctx.outputs[1] : nullptr;
        for (int i = 0; i < ctx.numFrames; ++i)
        {
            const float y = softClip(L[i] * volume_.process());
            L[i] = y;
            if (R) R[i] = y;
        }
        if (R) runFx(ctx, L, R);
    }

private:
    static constexpr int kNumVoices = 8;
    static constexpr int kChunk = 64;         // max samples rendered per inner loop (fixed scratch size)
    static constexpr int kCtrlInterval = 16;  // samples between coefficient updates

    // [V] Everything one note needs.
    struct Voice
    {
        PolyBlepOsc osc[3];
        Ladder filter;
        ADSR ampEnv, filtEnv;
        Smoother glide;           // smooths the MIDI note number, so glide is linear in pitch
        Xorshift32 rng{0x2545F491u};
        int note = -1;
        float velGain = 1.0f;
        int ctrl = 0;             // control-rate counter
    };

    // Per-block parameter snapshot (parameters are atomics that the UI thread writes).
    struct Settings
    {
        bool poly = false, legato = true;
        int prio = 1;
        float ratio[3] = {1, 1, 1};     // oscillator pitch ratio (range * tune)
        float level[3] = {1, 0, 0};
        float noise = 0, preGain = 1;
        float glideMs = 0, velSens = 0, cutoff = 1000, emph = 0, contour = 0, keyTrack = 0;
        float lfoPitch = 0, lfoFilter = 0, wheelPitch = 0, wheelFilter = 0;
    } s_{};

    static void waveFor(int choice, Wave& w, float& pw)
    {
        switch (choice)
        {
            case 0:  w = Wave::Triangle; pw = 0.5f;  break;
            case 1:  w = Wave::Saw;      pw = 0.5f;  break;
            case 2:  w = Wave::Square;   pw = 0.5f;  break;
            case 3:  w = Wave::Square;   pw = 0.33f; break;   // wide pulse
            default: w = Wave::Square;   pw = 0.15f; break;   // narrow pulse
        }
    }

    void updateBlockSettings(mpc::ProcessContext& ctx)
    {
        refreshVoiceMode();

        const int rangeIds[3] = {kOsc1Range, kOsc2Range, kOsc3Range};
        const int waveIds[3]  = {kOsc1Wave, kOsc2Wave, kOsc3Wave};
        const int tuneIds[3]  = {kOsc1Tune, kOsc2Tune, kOsc3Tune};
        const int levelIds[3] = {kOsc1Level, kOsc2Level, kOsc3Level};
        Wave waves[3]; float pws[3];
        for (int o = 0; o < 3; ++o)
        {
            s_.ratio[o] = std::exp2((float)(getInt(rangeIds[o]) - 2)) * centsToRatio(get(tuneIds[o]));
            s_.level[o] = get(levelIds[o]) * 0.01f;
            waveFor(getInt(waveIds[o]), waves[o], pws[o]);
        }
        s_.noise = get(kNoise) * 0.01f;
        s_.preGain = 1.0f + get(kDrive) * 0.01f * 5.0f;
        s_.glideMs = s_.poly ? 0.0f : glideKnobToMs(get(kGlide));
        s_.velSens = get(kVelSens) * 0.01f;
        s_.cutoff = get(kCutoff); s_.emph = get(kEmphasis) * 0.01f;
        s_.contour = get(kContour) * 0.01f; s_.keyTrack = get(kKeyTrack) * 0.01f;
        s_.lfoPitch = get(kLfoPitch); s_.lfoFilter = get(kLfoFilter) * 0.01f;
        s_.wheelPitch = get(kWheelPitch); s_.wheelFilter = get(kWheelFilter) * 0.01f;

        alloc_.setBendRange((float)getInt(kBendRange));
        volume_.setTarget(dbToGain(get(kVolume)));

        lfo_.setShape(1 + getInt(kLfoShape));      // Triangle, Saw, Square, S&H
        lfo_.setFrequency(get(kLfoRate));

        const float fa = get(kFAttack), fd = get(kFDecay), fs = get(kFSustain) * 0.01f, fr = get(kFRelease);
        const float aa = get(kAAttack), ad = get(kADecay), as = get(kASustain) * 0.01f, ar = get(kARelease);
        for (auto& v : voices_)
        {
            v.ampEnv.set(aa, ad, as, ar);
            v.filtEnv.set(fa, fd, fs, fr);
            v.glide.setTime(s_.glideMs, ctx.sampleRate);
            for (int o = 0; o < 3; ++o) { v.osc[o].setWave(waves[o]); v.osc[o].setPulseWidth(pws[o]); }
        }
    }


    // ----- master effects: EQ -> Chorus -> Delay ---------------------------------------
    void prepareFx(double sr)
    {
        sr_ = (float)sr;
        const int maxDelay = (int)(2.05 * sr) + 8;
        dlL_.prepare(maxDelay); dlR_.prepare(maxDelay);
        chL_.prepare((int)(0.040 * sr) + 8); chR_.prepare((int)(0.040 * sr) + 8);
        eqKey_[0] = -1.0f;      // force coefficient refresh
        resoKey_ = -1.0f;
        resetFx();
    }

    void resetFx()
    {
        eqLo_.reset(); eqMid_.reset(); eqHi_.reset();
        dlL_.reset(); dlR_.reset(); chL_.reset(); chR_.reset();
        hpS_[0] = hpS_[1] = lpS_[0] = lpS_[1] = 0.0f;
        resoBq_[0].reset(); resoBq_[1].reset();
        chPh_ = 0.0f; chPh2_ = 0.25f;
        dlT_ = -1.0f;
        eqWas_ = phWas_ = chWas_ = dlWas_ = false;
        std::memset(phZ_, 0, sizeof(phZ_)); phFbS_[0] = phFbS_[1] = 0.0f; phPh_ = 0.0f; phCnt_ = 0;
    }

    void runFx(mpc::ProcessContext& ctx, float* L, float* R)
    {
        const bool eqOn = getBool(kEqOn), phOn = getBool(kPhOn), chOn = getBool(kChOn), dlOn = getBool(kDlOn);
        if (!eqOn && !phOn && !chOn && !dlOn) { eqWas_ = phWas_ = chWas_ = dlWas_ = false; return; }

        // --- control-rate settings ---
        if (eqOn)
        {
            const float key[7] = {get(kEqLowFreq), get(kEqLowGain), get(kEqMidFreq), get(kEqMidQ), get(kEqMidGain), get(kEqHighFreq), get(kEqHighGain)};
            if (std::memcmp(key, eqKey_, sizeof(key)) != 0)
            {
                std::memcpy(eqKey_, key, sizeof(key));
                eqLo_.setCoeffs(BiquadCoeffs::lowShelf(sr_, key[0], 0.7071f, key[1]));
                eqMid_.setCoeffs(BiquadCoeffs::peak(sr_, key[2], key[3], key[4]));
                eqHi_.setCoeffs(BiquadCoeffs::highShelf(sr_, key[5], 0.7071f, key[6]));
            }
            eqOutT_ = dbToGain(get(kEqOutput));
            if (!eqWas_) { eqLo_.reset(); eqMid_.reset(); eqHi_.reset(); eqOut_ = eqOutT_; }
        }
        eqWas_ = eqOn;

        static const int kStageCounts[5] = {2, 4, 6, 8, 12};
        const int phStages = kStageCounts[clamp(getInt(kPhStages), 0, 4)];
        const float phFb = get(kPhFeedback) * 0.01f, phDepth = get(kPhDepth) * 0.01f, phCenter = get(kPhCenter);
        const float phMixT = get(kPhMix) * 0.01f, phInc = get(kPhRate) / sr_;
        if (phOn && !phWas_) { std::memset(phZ_, 0, sizeof(phZ_)); phFbS_[0] = phFbS_[1] = 0.0f; phMix_ = phMixT; phCnt_ = 0; }
        phWas_ = phOn;

        const float chSpeed = get(kChSpeed);
        const float chDepth = get(kChDepth) * 0.01f, chSpread = get(kChSpread) * 0.01f * 0.5f, chInt = get(kChIntensity) * 0.01f;
        const float chMixT = get(kChMix) * 0.01f;
        if (chOn && !chWas_) { chL_.reset(); chR_.reset(); chMix_ = chMixT; }
        chWas_ = chOn;
        const float chInc = chSpeed / sr_;
        const float chBase = 0.012f * sr_, chExc = chDepth * 0.007f * sr_;

        float dlTarget = 0.0f, shortL = 0.0f, shortR = 0.0f, cross = 0.0f, fb = 0.0f, resoAmt = 0.0f, dlMixT = 0.0f;
        if (dlOn)
        {
            const float maxT = (float)dlL_.maxDelay() - 2.0f;
            dlTarget = getBool(kDlSync) ? beatsToSamples(divisionBeats(getInt(kDlDiv)), ctx.transport.bpm, sr_)
                                        : msToSamples(get(kDlTime), sr_);
            dlTarget = clamp(dlTarget, 2.0f, maxT);
            const float ratio = get(kDlRatio) * 0.01f;
            shortL = ratio < 0.0f ? -ratio : 0.0f; shortR = ratio > 0.0f ? ratio : 0.0f;
            cross = get(kDlWidth) * 0.01f;
            fb = clamp(get(kDlFeedback) * 0.01f, 0.0f, 0.92f);
            resoAmt = get(kDlReso) * 0.01f * 0.3f;
            dlMixT = get(kDlMix) * 0.01f;
            hpA_ = 1.0f - std::exp(-2.0f * kPi * get(kDlHpf) / sr_);
            lpA_ = 1.0f - std::exp(-2.0f * kPi * get(kDlDamp) / sr_);
            const float rf = get(kDlResoFreq);
            if (rf != resoKey_) { resoKey_ = rf; const BiquadCoeffs c = BiquadCoeffs::bandpass(sr_, rf, 3.0f); resoBq_[0].setCoeffs(c); resoBq_[1].setCoeffs(c); }
            if (!dlWas_) { dlL_.reset(); dlR_.reset(); hpS_[0] = hpS_[1] = lpS_[0] = lpS_[1] = 0.0f; dlT_ = dlTarget; dlMix_ = dlMixT; }
        }
        dlWas_ = dlOn;

        // --- per-sample ---
        for (int i = 0; i < ctx.numFrames; ++i)
        {
            float x = L[i];
            if (eqOn)
            {
                x = eqHi_.process(eqMid_.process(eqLo_.process(x)));
                eqOut_ += (eqOutT_ - eqOut_) * 0.002f;
                x *= eqOut_;
            }
            float l = x, r = x;

            if (phOn)
            {
                phPh_ = wrapPhase(phPh_ + phInc);
                if ((phCnt_++ & 7) == 0)
                    for (int ch = 0; ch < 2; ++ch)
                    {
                        const float f = clamp(phCenter * std::exp2(phDepth * 2.5f * fastSin01(phPh_ + 0.25f * (float)ch)), 30.0f, sr_ * 0.4f);
                        const float t = std::tan(kPi * f / sr_);
                        phA_[ch] = (t - 1.0f) / (t + 1.0f);
                    }
                phMix_ += (phMixT - phMix_) * 0.002f;
                float* out[2] = {&l, &r};
                for (int ch = 0; ch < 2; ++ch)
                {
                    float sig = x + phFb * phFbS_[ch];
                    const float a = phA_[ch];
                    for (int st = 0; st < phStages; ++st)
                    {
                        const float y = a * sig + phZ_[ch][st];
                        phZ_[ch][st] = flushDenormal(sig - a * y);
                        sig = y;
                    }
                    phFbS_[ch] = fastTanh(sig);
                    *out[ch] = x + (sig - x) * phMix_;
                }
            }

            if (chOn)
            {
                chPh_ = wrapPhase(chPh_ + chInc); chPh2_ = wrapPhase(chPh2_ + chInc * 1.37f);
                const float inL = l, inR = r;
                chL_.write(inL); chR_.write(inR);
                const float aL = chL_.readLinear(chBase + chExc * fastSin01(chPh_));
                const float aR = chR_.readLinear(chBase + chExc * fastSin01(chPh_ + chSpread));
                const float bL = chL_.readLinear(chBase * 0.8f + chExc * fastSin01(chPh2_));
                const float bR = chR_.readLinear(chBase * 0.8f + chExc * fastSin01(chPh2_ + chSpread));
                const float norm = 1.0f / (1.0f + chInt);
                chMix_ += (chMixT - chMix_) * 0.002f;
                l = inL + (((aL + chInt * bL) * norm) - inL) * chMix_;
                r = inR + (((aR + chInt * bR) * norm) - inR) * chMix_;
            }

            if (dlOn)
            {
                dlT_ += (dlTarget - dlT_) * 0.0008f;            // smooths time changes (a short tape-style glide)
                const float dL = dlL_.readLinear(dlT_ * (1.0f - shortL));
                const float dR = dlR_.readLinear(dlT_ * (1.0f - shortR));
                const float fl = loopFilter(0, dL * (1.0f - cross) + dR * cross, resoAmt);
                const float fr = loopFilter(1, dR * (1.0f - cross) + dL * cross, resoAmt);
                dlL_.write(l + fb * fl);
                dlR_.write(r * (1.0f - cross) + fb * fr);        // width 100% = input on the left only: full ping-pong
                dlMix_ += (dlMixT - dlMix_) * 0.002f;
                l += (dL - l) * dlMix_;
                r += (dR - r) * dlMix_;
            }
            L[i] = softClip(l); R[i] = softClip(r);
        }
    }

    // High-pass -> damping low-pass (+ optional resonant band) on one channel of the feedback loop.
    float loopFilter(int ch, float x, float resoAmt)
    {
        hpS_[ch] = flushDenormal(hpS_[ch] + hpA_ * (x - hpS_[ch]));
        const float h = x - hpS_[ch];
        lpS_[ch] = flushDenormal(lpS_[ch] + lpA_ * (h - lpS_[ch]));
        float y = lpS_[ch];
        if (resoAmt > 0.0f) y += resoAmt * resoBq_[ch].process(h);
        return fastTanh(y);
    }

    // Mono/poly, legato and priority. Also called right after a program change, so a note that
    // arrives later in the same block already follows the new preset's voice mode.
    void refreshVoiceMode()
    {
        const int mode = getInt(kMode);
        if (mode != lastMode_) { panic(); lastMode_ = mode; }
        s_.poly = (mode == 1);
        s_.legato = getBool(kLegato);
        s_.prio = getInt(kMonoPrio);
    }

    // ----- MIDI -------------------------------------------------------------
    void handleMidi(const mpc::MidiEvent& ev)
    {
        if (ev.isNoteOn())
        {
            if (s_.poly) polyNoteOn(ev.note(), ev.velocity()); else monoNoteOn(ev.note(), ev.velocity());
        }
        else if (ev.isNoteOff())
        {
            if (s_.poly) { const int vi = alloc_.noteOff(ev.note()); if (vi >= 0) releaseVoice(vi); }
            else monoNoteOff(ev.note());
        }
        else if (ev.isProgramChange())
        {
            selectProgram(ev.data[1]);
        }
        else if (ev.isAllNotesOff())
        {
            panic();
        }
        else if (ev.isController() && ev.controller() == kPresetCC)
        {
            selectProgram(ev.controllerValue());
        }
        else if (ev.isController() && ev.controller() == cc::Sustain)
        {
            controllers_.handle(ev);
            const bool down = ev.controllerValue() >= 64;
            sustainDown_ = down;
            if (s_.poly) alloc_.setSustain(down, [this](int vi) { releaseVoice(vi); });
            else if (!down) monoPedalUp();
        }
        else if (ev.isPitchBend())
        {
            alloc_.setPitchBend(ev.pitchBend());
        }
        else controllers_.handle(ev);   // mod wheel, aftertouch, other CCs
    }

    // Apply a built-in program from the audio thread. (Plugin::setProgram() also schedules a reset(),
    // which would cut the notes that are sounding, so the values are written directly here.)
    void selectProgram(int index)
    {
        if (index < 0 || index >= (int)programs_.size()) return;
        currentProgram_ = index;
        const mpc::Program& p = programs_[(size_t)index];
        for (int k = 0; k < numParams() && k < (int)p.plainValues.size(); ++k) set(k, p.plainValues[(size_t)k]);
        refreshVoiceMode();
        if (ctx_) updateBlockSettings(*ctx_);   // a note later in this block must already use the new program
    }

    void releaseVoice(int vi) { voices_[vi].ampEnv.noteOff(); voices_[vi].filtEnv.noteOff(); }

    void panic()
    {
        alloc_.allNotesOff([this](int vi) { releaseVoice(vi); });
        for (int vi = 0; vi < kNumVoices; ++vi) releaseVoice(vi);
        alloc_.reset();
        stackN_ = 0; gateOn_ = false; sustainDown_ = false;
    }

    void startPhases(Voice& v)
    {
        v.osc[0].resetPhase(0.0f); v.osc[1].resetPhase(0.37f); v.osc[2].resetPhase(0.71f);
        v.filter.reset();
    }

    // ----- poly ---------------------------------------------------------------
    void polyNoteOn(int note, int vel)
    {
        const int vi = alloc_.noteOn(note, vel);
        Voice& v = voices_[vi];
        const bool wasSounding = v.ampEnv.isActive();
        v.note = note;
        v.velGain = lerp(1.0f, (float)vel / 127.0f, s_.velSens);
        v.glide.snap((float)note);
        if (!wasSounding) startPhases(v);
        v.ampEnv.noteOn(); v.filtEnv.noteOn();
        v.ctrl = 0;   // force a coefficient update on the first sample
    }

    // ----- [M] mono ---------------------------------------------------------------
    struct Held { int note = 0; int vel = 0; bool held = false; };

    void monoNoteOn(int note, int vel)
    {
        removeHeld(note);
        if (stackN_ == kMaxHeld) { for (int i = 1; i < kMaxHeld; ++i) stack_[i - 1] = stack_[i]; --stackN_; }
        stack_[stackN_++] = Held{note, vel, true};
        monoRetarget(true);
    }

    void monoNoteOff(int note)
    {
        for (int i = 0; i < stackN_; ++i)
        {
            if (stack_[i].note != note || !stack_[i].held) continue;
            if (sustainDown_) stack_[i].held = false;       // pedal keeps it in the stack
            else removeAt(i);
            break;
        }
        monoRetarget(false);
    }

    void monoPedalUp()
    {
        for (int i = stackN_ - 1; i >= 0; --i) if (!stack_[i].held) removeAt(i);
        monoRetarget(false);
    }

    void removeAt(int i) { for (int k = i + 1; k < stackN_; ++k) stack_[k - 1] = stack_[k]; --stackN_; }
    void removeHeld(int note) { for (int i = 0; i < stackN_; ++i) if (stack_[i].note == note) { removeAt(i); return; } }

    // Decide which note the single voice should play, and whether the envelopes retrigger.
    void monoRetarget(bool newPress)
    {
        Voice& v = voices_[0];
        if (stackN_ == 0)
        {
            if (gateOn_) { releaseVoice(0); gateOn_ = false; }
            return;
        }
        int ti = stackN_ - 1;                                   // Last
        if (s_.prio == 1) { ti = 0; for (int i = 1; i < stackN_; ++i) if (stack_[i].note < stack_[ti].note) ti = i; }   // Low
        else if (s_.prio == 2) { ti = 0; for (int i = 1; i < stackN_; ++i) if (stack_[i].note > stack_[ti].note) ti = i; } // High
        const Held& t = stack_[ti];
        const bool changed = (t.note != v.note);
        const bool sounding = v.ampEnv.isActive();
        v.velGain = lerp(1.0f, (float)t.vel / 127.0f, s_.velSens);

        if (!gateOn_)
        {
            // Fresh gate. Glide from the note still ringing out, if any.
            if (s_.glideMs > 0.0f && v.note >= 0 && sounding) v.glide.setTarget((float)t.note);
            else v.glide.snap((float)t.note);
            if (!sounding) startPhases(v);
            v.note = t.note;
            v.ampEnv.noteOn(); v.filtEnv.noteOn();
            gateOn_ = true;
            v.ctrl = 0;
        }
        else
        {
            if (changed)
            {
                if (s_.glideMs > 0.0f) v.glide.setTarget((float)t.note); else v.glide.snap((float)t.note);
                v.note = t.note;
            }
            if (!s_.legato && (newPress || changed)) { v.ampEnv.noteOn(); v.filtEnv.noteOn(); v.ctrl = 0; }
        }
    }

    // ----- [R] render ---------------------------------------------------------------
    // Render [from, to) of the block for all voices into outputs[0].
    void render(mpc::ProcessContext& ctx, int from, int to)
    {
        float* out = ctx.outputs[0];
        while (from < to)
        {
            const int n = (to - from) < kChunk ? (to - from) : kChunk;
            for (int i = 0; i < n; ++i) { controllers_.tick(); lfoBuf_[i] = lfo_.process(); }
            const float wheel = controllers_.modWheel();
            const float vibSemis = s_.lfoPitch + s_.wheelPitch * wheel;                       // pitch LFO depth, semitones
            const float filtDepth = clamp(s_.lfoFilter + s_.wheelFilter * wheel, 0.0f, 1.5f); // filter LFO depth

            for (int vi = 0; vi < kNumVoices; ++vi)
            {
                Voice& v = voices_[vi];
                if (!v.ampEnv.isActive()) continue;
                renderVoice(v, out + from, n, vibSemis, filtDepth);
                if (!v.ampEnv.isActive())
                {
                    alloc_.voiceFinished(vi);
                    if (vi == 0 && !s_.poly && !gateOn_) v.note = -1;
                }
            }
            from += n;
        }
    }

    void renderVoice(Voice& v, float* out, int n, float vibSemis, float filtDepth)
    {
        for (int i = 0; i < n; ++i)
        {
            const float fenv = v.filtEnv.process();
            const float aenv = v.ampEnv.process();

            // Control rate: pitch, cutoff and filter coefficients every kCtrlInterval samples.
            if ((v.ctrl++ % kCtrlInterval) == 0)
            {
                const float note = v.glide.value();
                const float lfo = lfoBuf_[i];
                const float hz = alloc_.noteToHz(note) * semitonesToRatio(lfo * vibSemis);
                for (int o = 0; o < 3; ++o) v.osc[o].setFrequency(hz * s_.ratio[o]);

                const float octaves = s_.contour * fenv * 6.0f                 // contour envelope: up to +-6 octaves
                                    + filtDepth * lfo * 3.0f                   // LFO / wheel: up to +-3 octaves
                                    + s_.keyTrack * (note - 60.0f) / 12.0f;    // key tracking around middle C
                v.filter.set(s_.cutoff * std::exp2(clamp(octaves, -10.0f, 10.0f)), s_.emph);
            }
            v.glide.process();   // per sample, so short glides stay accurate

            float mix = 0.0f;
            if (s_.level[0] > 0.0f) mix += v.osc[0].process() * s_.level[0];
            if (s_.level[1] > 0.0f) mix += v.osc[1].process() * s_.level[1];
            if (s_.level[2] > 0.0f) mix += v.osc[2].process() * s_.level[2];
            if (s_.noise > 0.0f)    mix += v.rng.nextBipolar() * s_.noise;
            mix *= 0.33f * s_.preGain;                                          // drive overloads the filter input

            out[i] += v.filter.process(mix) * aenv * v.velGain * 1.6f;
        }
    }

    static constexpr int kMaxHeld = 16;

    Voice voices_[kNumVoices];
    VoiceAllocator<kNumVoices> alloc_;     // poly allocation, plus pitch bend and note-to-Hz for both modes
    LFO lfo_;
    MidiControllers controllers_;
    Smoother volume_;
    float lfoBuf_[kChunk] = {0};

    Held stack_[kMaxHeld];                 // mono: keys currently down (or held by the pedal)
    int stackN_ = 0;
    bool gateOn_ = false;
    bool sustainDown_ = false;
    int lastMode_ = 0;

    mpc::ProcessContext* ctx_ = nullptr;   // valid only inside process()

    // master effects state
    float sr_ = 44100.0f;
    Biquad eqLo_, eqMid_, eqHi_;
    float eqKey_[7] = {-1, 0, 0, 0, 0, 0, 0};
    float eqOut_ = 1.0f, eqOutT_ = 1.0f;
    DelayLine chL_, chR_, dlL_, dlR_;
    float chPh_ = 0.0f, chPh2_ = 0.25f, chMix_ = 0.5f;
    float dlT_ = -1.0f, dlMix_ = 0.3f, hpA_ = 0.01f, lpA_ = 0.5f, hpS_[2] = {0, 0}, lpS_[2] = {0, 0}, resoKey_ = -1.0f;
    Biquad resoBq_[2];
    bool eqWas_ = false, phWas_ = false, chWas_ = false, dlWas_ = false;
    float phZ_[2][12] = {{0}}, phFbS_[2] = {0, 0}, phA_[2] = {0, 0}, phPh_ = 0.0f, phMix_ = 0.5f;
    int phCnt_ = 0;
};

MPC_PLUGIN_ENTRY(Sprocket)
