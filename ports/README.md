# Ports

**Easier: the ports page, with direct downloads and a report form: https://unkleblairy.github.io/BBL-MOD-SWAPPER/ports/**

FM-1 firmwares ported to the BBL Mod Swapper. Each one goes on your SD card and shows up in the Mod Swapper's menu.

**Get them all at once: press DOWNLOAD ALL on the [ports page](https://unkleblairy.github.io/BBL-MOD-SWAPPER/ports/)**. Or open a port's folder below for just that one.

| Port | Version | Original by | Status | Download |
|---|---|---|---|---|
| [BBL Jam Box](JAMBOX/) | 0.9 | Blairy (blairysbeatlab) | UNCONFIRMED | [JAMBOX.zip](JAMBOX/JAMBOX.zip) |
| [JIANT FM](JIANT/) | 10.8.42 | juanjiant-bit | UNCONFIRMED | [JIANT.zip](JIANT/JIANT.zip) |
| [SLOOP](SLOOP/) | 2.8.5 | isod89 | UNCONFIRMED | [SLOOP.zip](SLOOP/SLOOP.zip) |
| [X0X](X0X/) | 1.3 | Charles Vestal | UNCONFIRMED | [X0X.zip](X0X/X0X.zip) |

Plus **111 more ports, untested on hardware yet**: search and download them on the ports page: https://unkleblairy.github.io/BBL-MOD-SWAPPER/ports/#list

A port stays **UNCONFIRMED** until someone other than its porter tests it. Tried one? [Report it](https://github.com/UnkleBlairy/BBL-MOD-SWAPPER/issues/new?template=test-report.yml).

## Put ports on your SD card

1. Click a zip above, then press the download button (the arrow at the top right of the file view).
2. Unzip it. Inside is a `ROMS` folder.
3. Copy that `ROMS` folder to the top of your SD card. If the card already has a `ROMS` folder, let the files go into it.
4. Card back in the Teensy, switch the FM-1 on, pick the port in the menu.

Each port is one file: `NAME.R1`. The menu shows every port on the card (up to 160), BBL Jam Box first, the rest A to Z. Port files from before release 1.3 don't show: download them again.

One entry per firmware: each port is kept up to date with its newest version. Got `X0X13.R1` or `JIANT10.R1` from before? Delete them: `X0X.R1` and `JIANT.R1` are now the newest versions.

To remove a port, delete its file from `ROMS`. Its saves are in `DATA` on the card: delete those too if you don't want them.

## Post your own port

Porting a firmware is a job you can hand to an AI coding helper (Claude Code, Codex, Cursor and the like):

1. Copy the prompt in **[PORTING_PROMPT.md](PORTING_PROMPT.md)** into your AI helper, with the name of the FM-1 firmware you want ported.
2. It builds one `.R1` file. Test it on your Mod Swapper.
3. Open a **[New port](https://github.com/UnkleBlairy/BBL-MOD-SWAPPER/issues/new?template=new-port.yml)** issue, fill in the form and drag in a zip of the `.R1` file and your changed source. No git knowledge needed.

It gets added here as UNCONFIRMED, with your name on it.

Only firmwares whose licence allows it (GPL, MIT and the like). The original authors' credits stay on.
