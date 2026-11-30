<p align="center"><img src="branding/big1990-logo.png" alt="BIG1990" width="220"></p>

# Sprocket (BIG1990)

A three-oscillator, ladder-filter synth for Akai MPC standalone (MPC OS 3.10.1+), with a Mono / Poly switch.


## Screens (approximate previews)
These are mock-ups rendered from the real skin graphics with sample values; the plugin runs on the MPC touchscreen (1280x628).

**FILTER**

![Sprocket FILTER](docs/previews/sprocket-filter.jpg)

**OSC**

![Sprocket OSC](docs/previews/sprocket-osc.jpg)

**PLAY**

![Sprocket PLAY](docs/previews/sprocket-play.jpg)

**MOD FX**

![Sprocket MOD FX](docs/previews/sprocket-mod-fx.jpg)


## Sound path
osc1 + osc2 + osc3 + noise (white or pink) -> 12 Hz high-pass -> mixer (Drive overloads it) -> 4-pole ladder low-pass (Cutoff, Emphasis,
Contour envelope, Key Track, LFO, mod wheel) -> amp ADSR x velocity -> Volume -> soft clip.

## Pages
| Page | Controls |
|---|---|
| OSC | Per oscillator: Range (32'-2'), Wave (Tri, Saw, Square, Wide, Narrow), Tune (+-700 ct), Level. Then Noise, Drive, Velocity, Volume |
| FILTER | Cutoff, Emphasis, Contour (+-100%), Key Track; filter ADSR; amp ADSR; Vel>Filter, Noise Color (White / Pink) |
| PLAY | Mode (Mono/Poly), Glide, Legato, Mono Prio (Last/Low/High), Bend Range, Wheel>Pitch, Wheel>Filter, LFO Shape/Rate, LFO>Pitch, LFO>Filter |
| MOD FX | Chorus (On, Speed, Depth, Spread, Intensity, Mix); Phaser (On, Rate, Depth, Center, Feedback, Stages, Mix) |

## Mono vs Poly
Mode = Mono: one voice with Glide, Legato (no envelope retrigger while keys overlap) and Last / Low / High note priority.
Mode = Poly: 16 voices, oldest-first stealing. Changing Mode silences held notes.

## Presets (72, 6 banks)
Select with MIDI Program Change (0-71), or CC 3 (value 0-71) as a fallback. Names are descriptive of the classic sounds this style is known for.
Glide is a 0-10 knob (4 is about 0.2 s); no preset goes above 4. All mono patches use Last-note priority.
- **Lead** (0-11, 12): Rock Solo, Prog Lead, Fifths Lead, Octave Lead, Square Lead, Narrow Pulse, Flute, Oboe, Bagpipe, Trumpet, Cry Lead, Vibrato Solo
- **Synth** (12-23, 12): Mini Brass, Fat Brass, Soft Horn, Bassoon, Clarinet, English Horn, Cello, Violin Lead, Poly Strings, Poly Brass, Poly Organ, Sweep Synth
- **Keys** (24-35, 12): Clav, Harpsichord, Mono Piano, Vibes, Marimba, Kalimba, Glass Bell, Tine Piano, Pluck Keys, Soft Keys, Perc Organ, Mellow E-Piano
- **Pad** (36-47, 12): Warm Pad, Slow Strings, Choir, Analog Pad, Sweep Pad, Glass Pad, Space Pad, Dark Pad, Evolving Pad, Brass Pad, Air Pad, Bell Pad
- **Bass** (48-59, 12): Classic Bass, Fat Bass, Funky Bass, Sub Bass, Pluck Bass, Octave Bass, Dub Bass, Square Bass, Reso Bass, Fuzz Bass, Slap Bass, Squelch Bass
- **Motion** (60-71, 12): Kick Drum, Tom, Snare, Hi-Hat, Laser Zap, Wind, Wobble Bass, Siren, S&H Arp, Filter Sweep, Noise Sweep, Rise FX

## 2.1.0 - Chorus and Phaser back, 16 voices

- New **MOD FX** page: Chorus (speed, depth, spread, intensity, mix) and Phaser (rate, depth, center, feedback, 2-12 stages, mix). Both default to off, and the programs that used a chorus have it switched on again. EQ, Delay and Reverb stay removed for the future multi-effects plugin. The new controls are added at the end of the parameter list, so 2.0.0 automation keeps working.
- Poly mode is now **16 voices** (was 8).
- A smooth bus limiter ahead of the output soft clipper keeps big chords from clipping.
- Volume now goes up to +24 dB (was +6 dB) so programs that had been boosted by the removed EQ (the drums, for example) can be levelled properly. All programs re-levelled.

## 2.0.0 - engine update, effects removed

- Effects (EQ, Phaser, Chorus, Delay) removed; they will return as a separate multi-effects plugin. Parameter numbering changed, so projects saved with 1.x need their automation re-assigned.
- Per-voice analog behaviour: each voice and each oscillator has its own small, slowly drifting tuning, cutoff, envelope-time and level tolerance, and oscillators free-run (random start phase) instead of restarting at zero.
- The ladder now saturates at every pole (it used to saturate only at the loop input).
- A 12 Hz high-pass on the oscillator bus. New Vel>Filter control (default 25%; 127 velocity is unchanged, lower velocities are darker) and Noise Color (White / Pink).
- All 72 programs re-levelled for the new engine.

## 1.5.0 - new front panel

Redesigned screens: cream arcade look with colour-tab sections, chunky knobs and arcade push-buttons. Same sound and parameters as the previous version.

## Install
Copy `BIG1990 - VST - Sprocket` into `VST2 Plugins` on a USB drive/SD card; on the MPC enable
Preferences > Enhancements (Beta) > Enable Enhancements + External Plugin Support. Instrument only (not for MPC Sample).

## Status / honesty
* Tested in the SDK host simulator and a scripted host on a desktop: levels, mono/poly pitch, priority, legato, glide,
  pedal, bend, program/CC recall, stability at max Emphasis/Drive, 32/128/512 block sizes. Not yet run on MPC hardware.
* CPU on a desktop: roughly 3% of one core with 8 voices sounding (16 voices about twice that) (about twice the 1.x ladder, which saturated only once). 32-bit MPCs are much slower, so check
  8-voice playing on your unit; mono is cheap.
* The ladder is a zero-delay-feedback model with a tanh at the loop input and at every pole (resonance self-oscillates at 100%);
  it is not a component-level Moog emulation. The name "Model D" / "Minimoog" is a Moog trademark and is not used.
* The preset name on screen updates when the preset is chosen from the MPC; after a MIDI-driven change the sound
  changes but the MPC's preset name label may not refresh.
* License: MIT. DSP is the SDK's plus original code in `src/Sprocket.cpp`.

## Building
This folder is a plugin project for the [MPC Plugin Builder SDK](https://github.com/inmusic-software/mpc-plugin-builder-sdk). Copy it to `plugins/Sprocket` inside a checkout of the SDK, then:

    python3 tools/build.py plugins/Sprocket
    python3 tools/validate.py plugins/Sprocket
    python3 tools/package.py plugins/Sprocket

- `releases/` holds the last packaged build (see the release zips).
- `presets/` has the preset specs and generator scripts. `gen_presets.py` writes `src/presets.inc`. The measure/sweep scripts in `presets/tests/` normalise and check preset loudness with a scripted host (paths inside are for the original workspace).
- `tools/art2/` and `tools/gen/` generate the skins and page backgrounds. The logo is in `branding/` and the fonts are in `tools/fonts/`; some scripts still point at absolute paths from the original workspace, so adjust those if you re-run them.
