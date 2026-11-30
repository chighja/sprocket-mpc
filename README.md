<p align="center"><img src="branding/big1990-logo.png" alt="BIG1990" width="220"></p>

# Sprocket (BIG1990)

A three-oscillator, ladder-filter synth for Akai MPC standalone (MPC OS 3.10.1+), with a Mono / Poly switch.


## Screens (approximate previews)
These are mock-ups rendered from the real skin graphics with sample values; the plugin runs on the MPC touchscreen (1280x628).

**DELAY**

![Sprocket DELAY](docs/previews/sprocket-delay.jpg)

**EQ**

![Sprocket EQ](docs/previews/sprocket-eq.jpg)

**FILTER**

![Sprocket FILTER](docs/previews/sprocket-filter.jpg)

**MOD FX**

![Sprocket MOD FX](docs/previews/sprocket-mod-fx.jpg)

**OSC**

![Sprocket OSC](docs/previews/sprocket-osc.jpg)

**PLAY**

![Sprocket PLAY](docs/previews/sprocket-play.jpg)


## Sound path
osc1 + osc2 + osc3 + noise -> mixer (Drive overloads it) -> 4-pole ladder low-pass (Cutoff, Emphasis,
Contour envelope, Key Track, LFO, mod wheel) -> amp ADSR x velocity -> Volume -> soft clip.

## Pages
| Page | Controls |
|---|---|
| OSC | Per oscillator: Range (32'-2'), Wave (Tri, Saw, Square, Wide, Narrow), Tune (+-700 ct), Level. Then Noise, Drive, Velocity, Volume |
| FILTER | Cutoff, Emphasis, Contour (+-100%), Key Track; filter ADSR; amp ADSR |
| PLAY | Mode (Mono/Poly), Glide, Legato, Mono Prio (Last/Low/High), Bend Range, Wheel>Pitch, Wheel>Filter, LFO Shape/Rate, LFO>Pitch, LFO>Filter |
| EQ | EQ On; Low / Mid / High frequency and gain (+-15 dB), Mid Q, Output (+-20 dB) |
| MOD FX | Chorus On, Speed, Depth, Spread, Intensity, Mix; Phaser On, Rate, Depth, Center, Feedback, Stages (2-12), Mix |
| DELAY | Delay On, Time (1 ms-2 s), Sync + Division (tempo sync), Ratio, HPF, Width, Feedback, Damp, Reso, Reso Freq, Mix |

## Effects
Master effects, in order: EQ -> Phaser -> Chorus -> Delay. They start Off, and each preset stores its own effect settings
(a Program Change / CC 3 switches the effects along with the synth sound). Delay Ratio shortens the left (negative)
or right (positive) delay time; Width 100% is full ping-pong; Damp, HPF and Reso shape the feedback path.

## Mono vs Poly
Mode = Mono: one voice with Glide, Legato (no envelope retrigger while keys overlap) and Last / Low / High note priority.
Mode = Poly: 8 voices, oldest-first stealing. Changing Mode silences held notes.

## Presets (72, 6 banks)
Select with MIDI Program Change (0-71), or CC 3 (value 0-71) as a fallback. Names are descriptive of the classic sounds this style is known for.
Glide is a 0-10 knob (4 is about 0.2 s); no preset goes above 4. All mono patches use Last-note priority.
- **Lead** (0-11, 12): Rock Solo, Prog Lead, Fifths Lead, Octave Lead, Square Lead, Narrow Pulse, Flute, Oboe, Bagpipe, Trumpet, Cry Lead, Vibrato Solo
- **Synth** (12-23, 12): Mini Brass, Fat Brass, Soft Horn, Bassoon, Clarinet, English Horn, Cello, Violin Lead, Poly Strings, Poly Brass, Poly Organ, Sweep Synth
- **Keys** (24-35, 12): Clav, Harpsichord, Mono Piano, Vibes, Marimba, Kalimba, Glass Bell, Tine Piano, Pluck Keys, Soft Keys, Perc Organ, Mellow E-Piano
- **Pad** (36-47, 12): Warm Pad, Slow Strings, Choir, Analog Pad, Sweep Pad, Glass Pad, Space Pad, Dark Pad, Evolving Pad, Brass Pad, Air Pad, Bell Pad
- **Bass** (48-59, 12): Classic Bass, Fat Bass, Funky Bass, Sub Bass, Pluck Bass, Octave Bass, Dub Bass, Square Bass, Reso Bass, Fuzz Bass, Slap Bass, Squelch Bass
- **Motion** (60-71, 12): Kick Drum, Tom, Snare, Hi-Hat, Laser Zap, Wind, Wobble Bass, Siren, S&H Arp, Filter Sweep, Noise Sweep, Rise FX

## 1.5.0 - new front panel

Redesigned screens: cream arcade look with colour-tab sections, chunky knobs and arcade push-buttons. Same sound and parameters as the previous version.

## Install
Copy `BIG1990 - VST - Sprocket` into `VST2 Plugins` on a USB drive/SD card; on the MPC enable
Preferences > Enhancements (Beta) > Enable Enhancements + External Plugin Support. Instrument only (not for MPC Sample).

## Status / honesty
* Tested in the SDK host simulator and a scripted host on a desktop: levels, mono/poly pitch, priority, legato, glide,
  pedal, bend, program/CC recall, stability at max Emphasis/Drive, 32/128/512 block sizes. Not yet run on MPC hardware.
* CPU on a desktop: ~0.2% (mono) / ~1.6% of one core (8 voices sounding). 32-bit MPCs are much slower, so check
  8-voice playing on your unit; mono is cheap.
* The ladder is a zero-delay-feedback model with a tanh in the feedback path (resonance self-oscillates at 100%);
  it is not a component-level Moog emulation. The name "Model D" / "Minimoog" is a Moog trademark and is not used.
* The preset name on screen updates when the preset is chosen from the MPC; after a MIDI-driven change the sound
  changes but the MPC's preset name label may not refresh.
* License: MIT. DSP is the SDK's plus original code in `src/Sprocket.cpp`.

## Building
This folder is a plugin project for the [MPC Plugin Builder SDK](https://github.com/inmusic-software/mpc-plugin-builder-sdk). Copy it to `plugins/Sprocket` inside a checkout of the SDK, then:

    python3 tools/build.py plugins/Sprocket
    python3 tools/validate.py plugins/Sprocket
    python3 tools/package.py plugins/Sprocket

- `releases/` holds the last packaged build (sprocket-1.4.0-mpc.zip).
- `presets/` has the preset specs and generator scripts. `gen_presets.py` writes `src/presets.inc`. The measure/sweep scripts in `presets/tests/` normalise and check preset loudness with a scripted host (paths inside are for the original workspace).
- `tools/art2/` and `tools/gen/` generate the skins and page backgrounds. The logo is in `branding/` and the fonts are in `tools/fonts/`; some scripts still point at absolute paths from the original workspace, so adjust those if you re-run them.
