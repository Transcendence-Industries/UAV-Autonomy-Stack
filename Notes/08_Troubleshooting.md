# Troubleshooting: Beeps and Motor Sounds

This note applies to the project's [Holybro X500 v2 hardware stack](04_Hardware.md):
Pixhawk 6X running PX4, an M10 GPS/safety-switch/buzzer module, and four Holybro
BLHeli_S 20 A ESCs driving 2216 motors. It supports the
[hardware setup and initial test guide](06_Setup.md); it is not a substitute for the
QGroundControl (QGC) event messages, arming-check report, or the manuals for the exact
installed hardware and firmware.

**Safety first:** Remove all propellers before investigating sounds on the bench. If a
new sound occurs in flight, prioritize a controlled landing. Disconnect the flight
battery before inspecting or moving ESC, motor, or signal wiring. Never bypass an
arming check just to silence a warning.

## Identify the sound source

| Source | Where it seems to come from | Typical time |
|---|---|---|
| PX4 notification buzzer in/near the M10 GPS module | GPS mast/module rather than one arm | Boot, calibration, mode or safety changes, arming, and warnings |
| ESC-driven motor tone | One or all four motor arms; the motor windings make the sound | Flight-battery connection, ESC input initialization, or idle beacon |
| Mechanical motor/propeller noise | One rotating motor or propeller | During spin-up or flight, not a clean stationary beep |

For a source check **with propellers removed**, first power the Pixhawk from USB
without the flight battery: the ESCs have no battery supply, so any audible PX4
notification is from the buzzer. Then disconnect USB and connect the flight battery
for the normal ESC startup observation. Keep clear of the motor discs even without
propellers. The USB-only check may not produce every normal boot/ESC sound.

## BLHeli_S ESC and motor tones

The normal BLHeli_S sequence is three power-up tones, a lower tone when a valid
throttle signal is detected, then a higher tone after zero throttle is recognized.
These are **ESC input-arming tones**, not proof that PX4 has armed the aircraft.
All four ESCs can sound slightly out of sync. Exact pitch, loudness, timing, and
beacon settings depend on ESC firmware and configuration.

| What you hear | Likely interpretation | Check or action |
|---|---|---|
| Three short/rising tones from each arm at battery connection | Each ESC has started and can generate tones through its motor | Expect the later input/zero-throttle tones too; compare all four arms. This does not by itself verify the Pixhawk signal path. |
| Three tones followed by lower and higher tones | Normal ESC startup/input sequence | Confirm the vehicle is still **disarmed** in QGC; the tones do not authorize motor operation or flight. |
| Only the first three tones on one or more arms | ESC powered, but the input-arming sequence has not completed | With power off, inspect the relevant Pixhawk output assignment, ESC signal and ground leads, configured protocol, and disarmed/zero-throttle output. Do not assume a single cause. |
| No startup tones from one arm while the others sound normal | ESC/motor path differs from the other arms | Disconnect power. Check that ESC power reaches that arm and inspect its motor-phase connector, wiring, and ESC. Do not fly until explained. |
| Much weaker, rougher, or different tones on one arm | Possible motor-phase connection, motor, or ESC problem | Compare connections and perform a restrained, propeller-free one-motor test only after wiring inspection. |
| Short beep repeating after a period at zero throttle | Often the BLHeli_S idle **beacon**; its delay and strength are configurable | Verify it is coming from motor arms, the aircraft is disarmed, and QGC shows no warning. If timing or behavior changed unexpectedly, inspect ESC settings and input status. |
| Unexpected repeating tones immediately after power-on, especially with high throttle/output | Possible ESC throttle calibration or programming sequence | Disconnect battery. Check PX4 output configuration and the exact ESC instructions before trying again. Never perform calibration with propellers fitted. |
| Beeping with twitching or unequal motor starts | Possible invalid/intermittent command, input-range/protocol mismatch, or ESC/motor fault | Stop the motor test, disconnect power, and inspect wiring/configuration; compare one arm at a time with propellers off. |
| Scraping, grinding, clicking, or knocking while a motor rotates | Mechanical noise, not a reliable beep code | Stop. Inspect motor bell, bearing, shaft, mounting screws, propeller (if fitted), and anything touching the rotating assembly. |

For PWM/OneShot ESCs, follow the [PX4 ESC calibration procedure](https://docs.px4.io/main/en/advanced_config/esc_calibration)
when required by the configured output. DShot uses digital commands and does **not**
use throttle-endpoint calibration; on a Pixhawk with separate IO and FMU banks it
must be connected to a DShot-capable FMU output. Do not change protocols simply to
make a beep disappear. See [PX4 DShot setup](https://docs.px4.io/main/en/peripherals/dshot).

## PX4 buzzer tunes

PX4 tunes describe a state or broad warning category, not necessarily the root
cause. Their exact melody can differ by PX4 version. Use the [PX4 tune-meaning
reference](https://docs.px4.io/v1.12/en/getting_started/tunes) and, for the
installed release, the [PX4 tune definitions](https://github.com/PX4/PX4-Autopilot/blob/main/src/lib/tunes/tune_definition.desc).

| What you hear | Common PX4 meaning | Check or action |
|---|---|---|
| Startup melody | PX4 boot progress; the documented startup tune follows successful microSD mounting | Confirm boot completed and QGC connects. A tune alone is not a flight-readiness check. |
| Two-note SD-error tune during boot, possibly repeated | Missing, unmountable, or unformattable microSD card | With power off, inspect the card; verify QGC/log status before flight. |
| Positive/rising notification | Calibration succeeded, accepted command or mode change, or safety switch disabled | Confirm the intended state in QGC; safety disabled does not mean aircraft armed. |
| Neutral notification | Informational/valid state or safety switch enabled, depending on context | Confirm safety and arming state in QGC. |
| Negative/descending notification or arming-failure tune | Calibration/command/mode change rejected, or arming denied | Open QGC's **Fly View → flight-readiness indicator → Arming Check Report**; resolve the named issue. |
| Conspicuous arming warning tone | Vehicle has armed | Treat motors as live; disarm if arming was unintended. |
| Slow repeating battery warning | Low battery | Check voltage/current and planned reserve; land if airborne. |
| Fast/urgent repeating battery warning | Critical battery | Land promptly according to the configured battery failsafe and conditions. |
| Repeating generic error tune | Error condition; RC loss is one documented operational example | Inspect QGC events and RC/link status. The sound alone does not identify the failed subsystem. |
| Home-set melody | Home position initialized | Confirm the displayed home location is plausible before any mode relying on it. |
| Single beep during compass calibration | Prompt to rotate/reposition the vehicle | Follow QGC's calibration instructions. |

The [QGC Arming Check Report](https://docs.px4.io/main/en/flying/pre_flight_checks)
is the authoritative place to identify a failed pre-arm check; PX4 notes that LED
and sound warnings cannot give the same precise reason.

## Record an unknown sound

1. Note when it happened: USB-only boot, flight-battery connection, idle, arming,
   calibration, motor test, or flight. Record the aircraft/ESC firmware and PX4 version.
2. Record a short video/audio clip from a safe distance, including the M10 and all
   four arms if practical. Note which arm sounds different.
3. Save the simultaneous QGC event/status message, arming-check result, battery
   voltage, and whether USB or flight-battery power was connected.
4. For a motor-related anomaly, keep propellers off and compare each arm using the
   [one-at-a-time actuator test](06_Setup.md#stage-10--identify-map-and-test-motors).
5. Do not fly again until an unexplained warning or unequal motor behavior is resolved.

## Primary references

- [Holybro X500 v2 kit contents](https://holybro.com/products/px4-development-kit-x500-v2)
- [BLHeli_S Rev16.x manual](https://github.com/bitdump/BLHeli/blob/master/BLHeli_S%20SiLabs/BLHeli_S%20manual%20SiLabs%20Rev16.x.pdf)
- [PX4 tune meanings](https://docs.px4.io/v1.12/en/getting_started/tunes)
- [PX4 buzzer/safety-switch description](https://docs.px4.io/main/en/getting_started/px4_basic_concepts)
- [PX4 QGroundControl flight-readiness and arming checks](https://docs.px4.io/main/en/flying/pre_flight_checks)
- [PX4 actuator configuration and testing](https://docs.px4.io/main/en/config/actuators)
