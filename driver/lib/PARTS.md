# Driver parts: symbols, footprints, 3D models

Library nicknames: `driver` = `lib/driver.kicad_sym` and `lib/driver.pretty`. Model paths use `${KIPRJMOD}/lib/3dmodels/`, so they resolve from a project in `driver/`. Everything else is stock KiCad 10 or the installed CDFER JLCPCB library (`PCM_JLCPCB-*`).

## Picked parts (all JLC extended except the button)

| Part | LCSC | Symbol | Footprint | 3D model | Checked |
|---|---|---|---|---|---|
| LMG2100R044RARR | C22453052 | `driver:LMG2100R044RARR` | `driver:TI_RAR0017B_VQFN-FCRLF-17_4.5x5.5mm` | TI's own RAR0017B STEP, supplied by the owner | Drawn from TI land pattern and stencil (4229681/B). Copper, mask and paste plotted and compared. Pins match datasheet table |
| STM32G474RBT3 | C1235414 | `MCU_ST_STM32G4:STM32G474RBTx` | `Package_QFP:LQFP-64_10x10mm_P0.5mm` | Stock | Symbol and model exist. Pinout not compared pin by pin |
| INA240A2QPWRQ1 | C544529 | `Amplifier_Current:INA240A2PW` | `Package_SO:TSSOP-8_4.4x3mm_P0.65mm` | Stock | PW pinout matches. Pin 1 is NC in the datasheet, `GND` in the symbol; grounding it is allowed. Do not use the `D` symbol, its pinout differs |
| Shunt 3 mR HoYLR2512 | C5375459 | `Device:R` | `driver:R_Shunt_2512_Milliohm_HoYLR_3mR` | Stock R_2512 | Maker's pads are 2.1 x 4.0 with a 4.1 gap; stock 2512 pads are smaller. Two pads: take Kelvin traces from the inner pad edges |
| FC-SE2918-100M-28A | C3037600 | `driver:L_FC-SE2918-100M-28A` | `driver:L_Fangcheng_FC-SE2918` | SnapEDA, Coilcraft SER2918H-103KL (lookalike) | Datasheet land pattern. Pad 3 is N/C: solder it, connect it to nothing. Model leads land on the pads |
| GRM32EC72A106KE05L | C576517 | `Device:C` | `Capacitor_SMD:C_1210_3225Metric` | Stock | Standard 1210 |
| MA80V100M10X12 | C53120969 | `Device:C_Polarized` | `Capacitor_SMD:CP_Elec_10x12.5` | Stock | Maker gives no land pattern. Lead span fits the stock pads. Pad 1 is + |
| LM5166XDRCR | C2876564 | `Regulator_Switching:LM5166X` | `Package_SON:Texas_S-PVSON-N10_ThermalVias` | Stock | Pin 8 is VOUT on this fixed 5 V part (FB on the adjustable `LM5166`). All 10 pins and the pad match. `Texas_DRC0010J` fits too but has no model on disk |
| FNR5040S470MT | C167974 | `Device:L` | `Inductor_SMD:L_Changjiang_FNR5040S` | Stock | Matches datasheet 2.3 / 1.4 / 4.2 |
| AZ1117CH-3.3TRG1 | C92102 | `Regulator_Linear:AZ1117-3.3` | `Package_TO_SOT_SMD:SOT-223-3_TabPin2` | Stock | H package: 1 GND, 2 and tab OUT, 3 IN. Do not use `AZ1117CH2-3.3`, its pinout differs |
| SMCJ60A | C1975272 | `Device:D_Zener` | `Diode_SMD:D_SMC` | Stock | Pad 1 is cathode, goes to battery +. `Device:D_TVS` is bidirectional, so not used |
| S9B-PH-SM4-TB | C495694 | `Connector_Generic_MountingPin:Conn_01x09_MountingPin` | `driver:JST_PH_S9B-PH-SM4-TB_1x09-1MP_P2.00mm_Horizontal` | SnapEDA (JST) | Stock pads, copied only because the stock model file is absent |
| XY-S2B-PH-SM4-TB | C54582899 | `Connector_Generic_MountingPin:Conn_01x02_MountingPin` | `driver:JST_PH_S2B-PH-SM4-TB_1x02-1MP_P2.00mm_Horizontal` | SnapEDA (genuine JST part) | Same reason. Clone's land pattern is within 0.1 mm of the stock pads |
| NCP15XH103F03RC | C77131 | `Device:Thermistor_NTC` | `Resistor_SMD:R_0402_1005Metric` | Stock | Standard 0402 |
| TS-1088-AR02016 (**basic**) | C720477 | `PCM_JLCPCB-Connectors_Buttons` "Tactile Button, 160gf, 12V, 50mA, 4.0mm" | `Button_Switch_SMD:SW_SPST_TS-1088-xR020` | Stock | Pads match datasheet 3.4 / 5.5 / 2.0. The JLC symbol defaults to its own footprint; override it or keep it, both have models |
| TC2030-NL | none | `Connector:Conn_ARM_SWD_TagConnect_TC2030-NL` | `Connector:Tag-Connect_TC2030-IDC-NL_2x03_P1.27mm_Vertical` | None: bare pads, no part fitted | Exclude from BOM |
| UART header 1x02 | none | `Connector_Generic:Conn_01x02` | `Connector_PinHeader_2.54mm:PinHeader_1x02_P2.54mm_Vertical` | Stock | DNP, exclude from BOM |
| M3 hole | none | `Mechanical:MountingHole_Pad` | `MountingHole:MountingHole_3.2mm_M3_Pad_Via` | None: a hole | Same footprint as the user's other boards |

TS34031 (C481441) uses `driver:XFCN_TS34031`, copied from the LED board library.

## LMG2100 notes

The 3D model needs no rotation or offset: the STEP file already contains its own. Its lead outline was compared with our pads: every pad is covered, and the only points off copper are at the package corners.

SnapEDA's LMG2100 footprint was not used: its thermal vias are pads 18-32, which its symbol lacks, and they have only a 0.05 mm ring. Ours has no vias; add them in layout.

## JLC basic passives (basic status checked 2026-12-27)

Symbols are in `PCM_JLCPCB-Resistors`, `-Capacitors`, `-Inductors` and `-Diodes`.

| Value | Size | Rating | LCSC | Symbol |
|---|---|---|---|---|
| 100nF X7R | 0402 | 16 V | C1525 | `0402,100nF` |
| 100nF X7R | 0402 | 50 V | C307331 | `0402,100nF,(2)` |
| **100nF X7R** | 0805 | **100 V** | C28233 | `0805,100nF` |
| 1uF X5R | 0402 | 25 V | C52923 | `0402,1uF` |
| 1uF X5R | 0603 | 50 V | C15849 | `0603,1uF` |
| 10nF / 1nF X7R | 0402 | 50 V | C15195 / C1523 | `0402,10nF` / `0402,1nF` |
| 100pF C0G | 0402 | 50 V | C1546 | `0402,100pF` |
| 10uF X5R | 0603 | 10 V / 25 V | C19702 / C96446 | `0603,10uF` / `0603,10uF,(2)` |
| 10uF X5R | 0805 | 25 V | C15850 | `0805,10uF` |
| 22uF X5R | 0805 | 25 V | C45783 | `0805,22uF` |
| 22uF X5R | 0603 | 6.3 V (3.3 V rail only) | C59461 | `0603,22uF` |
| 0 / 10 / 33 / 100 ohm | 0402 | 50 V | C17168 / C25077 / C25105 / C25076 | `0402,<value>Ω` |
| 1k / 2.2k / 4.7k | 0402 | 50 V | C11702 / C25879 / C25900 | `0402,<value>Ω` |
| 10k / 100k | 0402 | 50 V | C25744 / C25741 | `0402,<value>Ω` |
| 4.99k / 20k | 0603 | 75 V | C23046 / C4184 | `0603,<value>Ω` |
| 100k / 220k / 1M | 0603 | 75 V | C25803 / C22961 / C22935 | `0603,<value>Ω` |
| Ferrite 120 ohm, 2 A | 0603 | n/a | C14709 | `Ferrite,0603,(2)` |
| Red LED | 0603 | n/a | C2286 | `LED,0603,Red` |

**Anything on the battery rail (58.8 V max):** 0402 resistors are rated 50 V, so use 0603 (75 V) for divider tops. The only basic 100 V ceramic found was C28233; bulk ceramic there is C576517.
