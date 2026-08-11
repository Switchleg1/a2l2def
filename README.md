# a2l2def

Loads an A2L and writes every CHARACTERISTIC out as a TunerPro definition
(`.xdf`) and an ECULeg definition (`.xml`).

`xdfwrite.py`, `xmlwrite.py` and `hvalue.py` are copied unmodified from
`Switch-Patch/Tools/h2def`, so a definition produced here has the same shape as
one produced by `h2def` and both can be regenerated from the same writers.

## Install

```
install.bat
```

## Run

```
run.bat
```

Load an `.a2l` or `.a2ldb` on the Database tab, then set the title, address map
and filters on the Export tab and press Export.  The first load of an `.a2l`
builds an `.a2ldb` beside it and takes a few minutes, later loads reuse it.

## Command line

```
python a2l2def.py SC8LB731_C_ro.a2ldb -o "def/LB7 A2L"
```

Writes `def/LB7 A2L.xdf` and `def/LB7 A2L.xml` without showing the window.

| Option | Meaning |
| --- | --- |
| `-o, --output FILE` | Write the definitions and exit, the extension is replaced with `.xdf` and `.xml` |
| `-t, --title TITLE` | Definition title, defaults to the EPK of the A2L |
| `-m, --map MAP` | Address map, `"0xA0800000:0x200000, 0x80040000:0x40000"` |
| `-c, --category MODE` | `function` (default), `group` or `none` |
| `-r, --root CATEGORY` | Category every table is placed in |
| `-y, --types TYPES` | `VALUE,CURVE,MAP,CUBOID,VAL_BLK,ASCII` |
| `-f, --filter TEXT` | Only export characteristics whose name contains TEXT |
| `--xdf-only` / `--xml-only` | Write only one of the two formats |

## Address map

A2L addresses are ECU addresses, a definition needs offsets into the bin file.
The address map is a list of `a2l address : bin offset` pairs, one per flash
block, and it is seeded from the FLASH `MEMORY_SEGMENT`s of the A2L using the
Simos convention - code flash from `0x80000000` maps 1:1, calibration flash from
`0xA0800000` follows it at `0x200000`.  Check it before exporting, a different
bin layout needs different offsets.

## What gets converted

| A2L | Definition |
| --- | --- |
| `VALUE` | 1x1 table |
| `CURVE` | table with an x axis |
| `MAP` | table with an x and a y axis |
| `CUBOID` | one table per slice of the third axis, titled `name [n]` |
| `VAL_BLK`, `ASCII` | 1 x n table using `MATRIX_DIM` or `NUMBER` |
| `COM_AXIS`, `RES_AXIS` | axis read from the referenced `AXIS_PTS` |
| `STD_AXIS` | axis read from the characteristic's own record layout |
| `FIX_AXIS` | axis calculated and written as labels, xdf only |
| `RAT_FUNC` | linear conversions become the table equation |
| `TAB_VERB` | raw values, the verbal table is appended to the description |

Addresses are resolved by walking the `RECORD_LAYOUT` in `POSITION` order and
applying the `ALIGNMENT_*` borders from `MOD_COMMON`, so `NO_AXIS_PTS_X` and
embedded axes are accounted for rather than assumed away.

Categories come from the `FUNCTION` that lists the characteristic in its
`DEF_CHARACTERISTIC`, or from the `GROUP` tree when the A2L has no functions.

## Known limits of the shared writers

These come from `xmlwrite.py` and apply to the `.xml` only, the `.xdf` is
unaffected:

- storage types are written as `uint8` / `uint16` / `float`, a signed 8 or 16
  bit table is written as unsigned and a 32 bit integer table as float
- an axis without stored data (`FIX_AXIS`) cannot be represented, the table is
  written without it
