# Hardware

## Final Hardware Stack

| Subsystem | Selected hardware |
|---|---|
| Development platform | Holybro X500 v2 Development Kit |
| Flight controller | Pixhawk 6X |
| Flight controller storage | SanDisk Extreme U3 32 GB microSD |
| GNSS and compass | Holybro M10 GPS |
| Ground station telemetry | Holybro SiK Telemetry Radio V3, 433 MHz |
| RC transmitter | RadioMaster TX16S MK3, internal ExpressLRS module |
| RC receiver | RadioMaster XR4 Gemini Xrossband ExpressLRS receiver |
| Flight battery | 4S LiPo, ≥5000 mAh, ≥20C, XT60; currently GNB 5500 mAh 4S 70C |
| Transmitter battery | RadioMaster 5000 mAh 2S Li-ion pack |
| Battery charger | 1–6S LiPo/Li-ion balance charger; currently ISDT K1 |
| Companion computer | Raspberry Pi 5 8GB; possible future upgrade to NVIDIA Jetson Orin Nano 8GB |
| Companion computer storage | SanDisk High Endurance 128 GB microSD |
| Companion computer regulator | Holybro UBEC 5A (3–14S), SKU 15034 |
| RC regulatory configuration | EU LBT-compatible ExpressLRS regulatory domain; see [`05_Governance.md`](05_Governance.md) |

Autonomy sensors have not been selected yet.

## Holybro X500 v2 Development Kit

Selected kit variant: **Pixhawk 6X / M10 / 433 MHz**.

References: [Holybro product page](https://holybro.com/products/px4-development-kit-x500-v2) and [Holybro documentation](https://docs.holybro.com/drone-development-kit/px4-development-kit-x500v2).

The kit supplies the core airframe and flight-control hardware:

- X500 v2 500 mm carbon-fiber frame
- Pixhawk 6X flight controller and power module
- Holybro M10 GPS/compass module
- SiK Telemetry Radio V3 pair at 433 MHz
- four Holybro 2216 KV920 motors
- four BLHeli S 20 A ESCs with XT30 connectors, compatible with a 4S battery
- six 1045 propellers
- power-distribution board with an XT60 battery input and XT30 outputs
- mounting provisions for a companion computer, depth camera, and rail-mounted payloads

Relevant platform specifications:

| Property | Specification |
|---|---|
| Wheelbase | 500 mm |
| Frame weight | 610 g |
| Landing-gear height | 215 mm |
| Space between frame plates | 28 mm |
| Rail system | Two 10 mm diameter, 250 mm long rails |
| Manufacturer battery recommendation | 4S 2000–5000 mAh LiPo |
| Reference hover time | Approximately 18 minutes without additional payload, tested with 5000 mAh |
| Reference maximum payload | Approximately 1 kg with a 4S 5000 mAh battery at 70% throttle |

The flight-time and payload figures are manufacturer reference values, not project requirements. Actual results will depend on battery mass and condition, payload, propellers, weather, and flight profile.

## Pixhawk 6X

Reference: [Holybro technical specifications](https://docs.holybro.com/autopilot/pixhawk-6x/technical-specification).

The Pixhawk 6X uses an STM32H753 flight-management processor: a 480 MHz Arm Cortex-M7 with 2 MB flash and 1 MB RAM. A separate STM32F103 I/O processor handles flight-control I/O.

The exact onboard sensor set depends on the hardware revision. Holybro currently documents Rev 8 with three ICM-45686 IMUs, ICP20100 and BMP388 barometers, and a BMM150 magnetometer. The revision should therefore be recorded when the kit arrives rather than inferred from the product name.

## M10 GPS

Reference: [Holybro M10 GPS overview](https://docs.holybro.com/gps-and-rtk-system/m8n-m9n-m10-gps/standard-m10-m9n-m8n-gps/overview).

The Holybro M10 combines a u-blox M10 GNSS receiver with an IST8310 compass. It can receive up to four constellations concurrently from GPS, Galileo, GLONASS, BeiDou, and QZSS.

| Property | Specification |
|---|---|
| Frequency bands | GPS L1, Galileo E1, GLONASS L1, BeiDou B1, SBAS L1, QZSS L1 |
| Position accuracy | 2.0 m CEP |
| Navigation update rate | Up to 25 Hz with one GNSS; up to 10 Hz with four concurrent GNSS |
| Output protocols | UBX and NMEA |
| Default baud rate | 115200 baud |
| PX4 support | PX4 1.14 or newer |

## SiK Telemetry Radio V3

Reference: [Holybro SiK Telemetry Radio V3 documentation](https://docs.holybro.com/radio/sik-telemetry-radio-v3).

The 433 MHz SiK radio provides the bidirectional serial link between the Pixhawk and the ground station. It is a transparent UART link designed for MAVLink and supports PX4 and QGroundControl.

For the 100 mW model, Holybro documents 20 dBm maximum RF power, a 414–460 MHz frequency band, 2–250 kbit/s RF data rates, and an advertised line-of-sight range of 300–500 m with its 2 dBi antenna. The supplied radios' exact model and output rating should be verified from their labels when the kit arrives. Range is an environmental reference, not an operational guarantee.

The applicable German RF constraints are collected in
[`05_Governance.md`](05_Governance.md); their implementation and verification
remain in the [hardware setup guide](06_Setup.md).

## RadioMaster TX16S MK3 and XR4

References: [TX16S MK3 product page](https://radiomasterrc.com/products/tx16s-mk3-radio-controller), [XR4 product page](https://www.radiomasterrc.com/products/xr4-gemini-xrossband-dual-band-expresslrs-receiver), and [ExpressLRS firmware options](https://www.expresslrs.org/quick-start/firmware-options).

The RC control link uses ExpressLRS Gemini Xrossband across 2.4 GHz and sub-GHz frequencies. Both transmitter and receiver use two Semtech LR1121 transceivers.

### TX16S MK3

| Property | Specification |
|---|---|
| Firmware | EdgeTX 3.0.0 or newer |
| Internal RF module | ExpressLRS, 2 × LR1121 |
| Frequency | 2.4 GHz and sub-GHz 900 MHz |
| Channels | Up to 16 |
| Gimbals | V6 Hall-sensor gimbals |
| Display | 5-inch, 800 × 480 IPS touchscreen |
| Supply voltage | 6.6–8.4 V DC |
| Weight | 813 g without battery |

The transmitter is powered by RadioMaster's [5000 mAh 2S pack](https://radiomasterrc.com/products/21700-5000mah-battery-for-tx16s-mkii). Despite sometimes being listed informally as a LiPo, the manufacturer specifies a 7.4 V, 37 Wh **Li-ion** battery made from two 21700 cells. It weighs 155 g, has JST-XH and XT30 connectors, and supports a maximum charge current of 2 A.

### XR4

| Property | Specification |
|---|---|
| RF architecture | True-diversity, dual-band, 2 × LR1121 |
| Frequency | 2.4 GHz and sub-GHz 900 MHz |
| Receiver interfaces | CRSF and secondary UART |
| Supply voltage | 4.5–8.4 V DC |
| Telemetry power | 100 mW |
| Refresh rate | 50 Hz minimum; up to DK500/K1000 modes |
| Dimensions | 22 × 18 × 4 mm |
| Weight | 1.7 g without antennas |

The transmitter and receiver support project configurations subject to the German RF rules
in [`05_Governance.md`](05_Governance.md). The matching firmware, domain, and
powered-test procedure are specified in the [hardware setup guide](06_Setup.md).

## Flight Battery

The currently selected pack is the [**GNB 5500 mAh 4S 70C LiPo**](https://www.gaoneng.shop/products/gaoneng-gnb-4s-14.8v-5500mah-70c-xt90-lipo-battery-t-plug). The model records the present implementation, while the requirements below define compatibility for this or any replacement battery:

- 4S LiPo chemistry and voltage
- at least 5000 mAh nominal capacity
- 20C minimum continuous discharge rating
- XT60 power connector
- physical dimensions and mass compatible with the X500 v2 battery tray and payload budget

Relevant properties of the selected pack are:

| Property | Specification |
|---|---|
| Nominal voltage | 14.8 V |
| Configuration | 4S1P |
| Capacity | 5500 mAh / 81.4 Wh |
| Continuous discharge rating | 70C |
| Approximate dimensions | 139 × 44 × 36 mm |
| Approximate mass | 452 g |
| Aircraft connector requirement | XT60 |

GNB offers this pack with different discharge connectors, so the connector variant must be confirmed before installation. The aircraft requires XT60 with verified polarity.

Holybro's documented battery range ends at 5000 mAh. The selected 5500 mAh pack must therefore be validated as an engineering deviation: verify tray fit, connector polarity, all-up mass, center of gravity, payload margin, current capability, and measured flight-time benefit before operational use. Future replacements do not need to be the same model, provided they satisfy the requirements and pass the same checks.

## Battery Charger

The currently selected charger is the **ISDT K1** ([product page](https://www.isdt.co/k1-2.html?lang=en), [manual](https://www.isdt.co/down/pdf/K1.pdf)). The model records the present implementation, while the requirements below define compatibility for this or any replacement charger:

- support for at least 2S Li-ion and 4S LiPo batteries
- per-cell balance charging for lithium battery packs
- selectable battery chemistry and cell count
- adjustable charge current, including 2 A or less for the transmitter battery
- at least 5.5 A and approximately 100 W output capability to charge the selected flight battery at up to 1C
- compatible main and balance connections, using appropriate charge leads where required
- incorrect-cell-count and abnormal-voltage protection
- operation from 100–240 V AC mains; DC input is optional

Relevant properties of the selected charger are:

| Property | Specification |
|---|---|
| Input | 100–240 V AC or 10–30 V DC |
| Charging current | 0.1–10 A per channel |
| Balance current | Up to 0.5 A per cell |
| Maximum charging power | 100 W on AC; up to 250 W per channel on DC |
| Lithium support | 1–6S LiPo, Li-ion, LiFe, and LiHV |

Battery chemistry, cell count, charge current, and terminal voltage must be configured for the connected pack. The TX16S supports internal charging for its RadioMaster battery. If the K1 is used instead, it requires a suitable charge lead and balance connection; the pack must be configured as Li-ion and kept within its manufacturer-specified 2 A maximum charge current. It must not be charged using the flight battery's LiPo settings.

Future replacements do not need to be the same model, provided they satisfy these requirements and support the required battery connectors safely.

## Companion Computer

### Power Supply: Holybro UBEC 5A

The Raspberry Pi is powered from the flight battery through a [**Holybro UBEC 5A (3–14S), SKU 15034**](https://holybro.com/products/ubec-5a-3-14s). This synchronous step-down regulator accepts the aircraft's 4S supply and must be configured for its 5.2 V output before connection to the Pi.

| Property | Specification |
|---|---|
| Supported input | 3–14S LiPo / 8–60 V DC |
| Selected output | 5.2 V |
| Continuous output at 5.2 V | 5 A / 26 W |
| Burst current | 10 A |
| Efficiency | Greater than 90% |
| Protection | Input TVS, over-current, short-circuit, over-temperature, and low-voltage cutoff |
| Dimensions | 35 × 24 × 6.5 mm |
| Weight | 6.7 g |

The voltage is selected by bridging solder pads on the UBEC. Before connecting the Raspberry Pi, verify the 5.2 V setting, output polarity, connector current rating, and voltage at the Pi under peak load. The UBEC supplies regulated DC but does not provide USB-C Power Delivery negotiation; the final power connection and Raspberry Pi configuration must therefore be validated to ensure the Pi accepts the available 5 A and does not restrict peripheral power. The UBEC's draw, wiring, cooling, and failure behavior must also be included in the aircraft power and safety budgets.

### Raspberry Pi 5 8GB

The initial companion computer is a [**Raspberry Pi 5 with 8 GB RAM**](https://www.raspberrypi.com/products/raspberry-pi-5/). See also the Raspberry Pi documentation for [getting started](https://www.raspberrypi.com/documentation/computers/getting-started.html) and [power requirements](https://www.raspberrypi.com/documentation/hardware/raspberrypi/power/raspberry-pi-5.html). Its relevant capabilities are:

- 2.4 GHz quad-core 64-bit Arm Cortex-A76 CPU
- 8 GB LPDDR4X-4267 memory
- dual-band Wi-Fi and Bluetooth 5/BLE
- Gigabit Ethernet
- two USB 3.0 and two USB 2.0 ports
- two four-lane MIPI camera/display interfaces
- PCIe 2.0 x1 for optional high-speed storage or accelerators

Raspberry Pi recommends 5 A for full performance and peripheral power; a 3 A supply reduces the available USB peripheral current. Active cooling is recommended for sustained workloads. The cooling solution, enclosure, and Pixhawk communication interface still need to be selected and included in the payload and power budgets.

### Possible NVIDIA Jetson Orin Nano 8GB Upgrade

The Raspberry Pi may later be replaced by an **NVIDIA Jetson Orin Nano 8GB** if perception or machine-learning workloads require GPU acceleration. See NVIDIA's [Jetson module specifications](https://developer.nvidia.com/embedded/jetson-modules) and [Jetson Orin Nano overview](https://www.nvidia.com/en-us/autonomous-machines/embedded-systems/jetson/back-to-school/). The platform provides a six-core Arm Cortex-A78AE CPU, an Ampere GPU with 1024 CUDA cores and 32 Tensor Cores, and 8 GB LPDDR5 memory.

This is an upgrade path, not part of the initial build. Its carrier board, storage, cooling, physical mounting, software environment, and 7–25 W power profile would require a new integration review before installation.

## Removable Storage

### Raspberry Pi Storage

The Raspberry Pi uses a [**SanDisk High Endurance 128 GB microSDXC UHS-I card**](https://www.sandisk.com/en-gb/products/memory-cards/microsd-cards/sandisk-high-endurance-uhs-i-microsd?sku=SDSQQNR-128G-ZN6IA) as its initial boot and application storage. The endurance-oriented card is intended to tolerate repeated writes better than a general-purpose card, which is useful for operating-system activity, ROS data, and local logs.

| Property | Specification |
|---|---|
| Capacity | 128 GB |
| Speed classes | Class 10, U3, V30 |
| Sequential read speed | Up to 100 MB/s |
| Sequential write speed | Up to 40 MB/s |
| Manufacturer endurance reference | Up to 10,000 hours of Full HD video recording |

The endurance figure describes the manufacturer's video-recording test workload and is not a prediction of service life in the UAV. Log rotation, free-space monitoring, clean shutdown handling, and regular backups are still required. Storage performance and reliability should be verified under the project's actual ROS and sensor workload.

### Pixhawk Storage

The Pixhawk uses a [**SanDisk Extreme U3 32 GB microSDHC UHS-I card**](https://www.sandisk.com/en-ca/products/memory-cards/microsd-cards/sandisk-extreme-uhs-i-microsd-160-mbps?sku=SDSQXVF-032G-AN6MA) for flight logs and other PX4 data. [PX4's logging documentation](https://docs.px4.io/main/en/dev_log/logging) states that 32 GB is the maximum supported Pixhawk card capacity and specifically recommends the SanDisk Extreme U3 32 GB.

| Property | Specification |
|---|---|
| Capacity | 32 GB |
| Speed classes | Class 10, U3, V30, A1 |
| Sequential read speed | Up to 100 MB/s |
| Sequential write speed | Up to 60 MB/s |

Advertised transfer speeds are card maxima and may not be reached by the flight controller. Before flight, the card must be formatted for PX4, detected successfully at boot, and checked for reliable log creation and retrieval.
