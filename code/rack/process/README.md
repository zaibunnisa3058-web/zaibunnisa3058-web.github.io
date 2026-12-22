# DC01 B | Checking the groove depth before joining

A 3.011 mm reading can leave an opening as deep as 3.021 mm. The two hydraulic targets can still hold. Hold that reading for review until measurement error and the joining process are understood.

[Interactive calculation](https://zaibunnisa3058-web.github.io/examples/cold-plate-depth/) · [Six page report](DepthReview.pdf) · [Process sheets P1](ProcessSheets.pdf) · [Assembly drawing B](../drawing.pdf) · [Complete project](https://zaibunnisa3058-web.github.io/code/rack/package.zip)

This is an independent design exercise. It uses proposed inspection positions and assumed error bounds. No prototype readings, shop capability data or client specifications were used. The drawings are for design review. No production release, pressure rating or leak test is implied.

## Which file to use

* [BeforeDrilling.FCStd](BeforeDrilling.FCStd) is an editable FreeCAD model with individual values for six groove depths, widths and centre locations. The two solids use the finished outer envelope. The cover is shown in its seated position. A zero thickness interface is assumed. No machining stock has been added.
* [BeforeDrilling.step](BeforeDrilling.step) contains the two nominal undrilled solids. [Undrilled.dxf](Undrilled.dxf) uses mm. The base starts at X = 0 and the cover at X = 235. POCKETS marks open grooves. INSPECTION marks 18 reading locations. Neither is a through cut. Do not send these layers directly to a machine.
* The [assembly drawing](../drawing.pdf), [drilled STEP](../assembly.step) and [joined model](../inspection/DC01_B.FCStd) apply to the later drilling operation. Use the finished drawing for geometric controls and the [mounting study](https://zaibunnisa3058-web.github.io/examples/cold-plate-inspection/) for fixture clearance. The [parts list](../parts.csv) calls for one base and one cover. No joining material has been selected.
* The [station list](station_plan.csv) gives X from the left end and Y from the lower long edge in plan view. Match these edges to finished C and B. Use the underside as the primary support and reference the readings to local lands beside each groove. Confirm the datum transfer on the finished plate.

## Reproduce in a clean copy

Download the complete project and extract it. Preserve the folders. The scripts read the original DC01 calculation and drawing helpers outside this directory. From the archive root run the following commands with assertions enabled. On Windows use equivalent paths and a FreeCAD compatible interpreter.

    sha256sum -c SHA256SUMS.txt
    cd code/rack/process
    python -m pip install numpy scipy matplotlib pillow cadquery ezdxf reportlab pymupdf
    python depth_check.py
    /usr/bin/python3 blanks.py
    python sheets.py
    python plot.py

For a fresh native model and STEP export in the working copy use this command before running the drawing script again.

    /usr/bin/python3 blanks.py --build

The FreeCAD runs used Python 3.13.5 with FreeCAD 1.0.0 on Debian. Set FREECAD_LIB to the FreeCAD library directory if it differs from /usr/lib/freecad/lib. FreeCAD has to match the interpreter. The other scripts used Python 3.12.16, NumPy 2.3.5, SciPy 1.17.0, CadQuery 2.7.0, ezdxf 1.4.5, Matplotlib 3.10.8, Pillow 13.0.0, ReportLab 4.4.10 and PyMuPDF 1.26.6. Rendering needs DejaVu Sans, FFmpeg with libx264 and a writable working directory.

The checked report is supplied as PDF. The scripts recreate the calculation, geometry, sheets, charts and video. The STEP, native and DXF exports carry timestamps or file identifiers. Compare geometry and dimensions when rerunning, as the regenerated files can have different hashes. Do not modify the originals before checking the supplied archive.

## Calculation

The operational limits and water properties are from the [parent study](../README.md). The proposed gauge bound E = 3 µm and joining bound J = 7 µm are illustrative maximum magnitudes. No probability model is assumed. For a symmetric allowed reading departure R, an adverse combination gives a finished departure T = R + E + J. The drawing permits 20 µm. The worst signs may differ among passages. A process with proven common changes across all passages could be less restrictive. Local bow, corner radii, debris and width changes need other checks.

For each R from 0 to 25 µm, readings.csv gives the possible opening range, minimum flow, highest straight passage pressure loss and three logical results. A one means the corresponding limit holds throughout the assumed range. A zero means at least one configuration can miss it. The two hydraulic extremes generally occur at different dimensions. The report gives the governing equations and a substitution. Each conductance in the file is in mL/(min·Pa).

For a given finished half range T, a and b are the least and greatest conductances at the shortest length and lowest viscosity. The flow minimum occurs with one small passage at the largest pressure deficit and five large passages at zero deficit. For positive flow, increasing that passage's conductance raises its flow. Increasing a competing conductance reduces it. Lowering the common viscosity or length increases the penalty from a fixed pressure difference. The pressure maximum uses the lowest conductance c at the longest length and highest viscosity. Five passages see the largest deficit and one sees none. See ../window.py and ../design.py for the earlier model.

The root search in thresholds.csv varies the finished half range in [0, 60] µm until each hydraulic limit is met. The column joint_reading_limit_um is min(20, flow limit, loss limit) less E and J. A negative value means no reading interval guarantees the three targets. allowance.csv isolates the dimensional rule for other E and J. Rejecting a proposed reading range does not show that a particular manufactured part is defective.

## Independent checks

* The file [crosscheck.csv](crosscheck.csv) compares an analytical bound using a single series through odd index 801 with an enumeration using a double sine series through odd index 511 in each direction. At each of seven height allowances it tests 4⁶ section combinations, 63 extreme pressure patterns, both lengths, both common viscosity limits and both delivered flows. The 1 Pa spread and 612 mL/min command are fixed. All mass residuals are volumetric flow differences in mL/min at constant density. The calculation uses no spatial grid or time integration.
* [solids.csv](solids.csv) records a nominal check, deep grooves, one shallow groove, the lifted cover and a fresh reopen. The two volume difference columns are evaluated only at nominal dimensions. Subtract the eight holes and compare both solids against the existing assembly. The acceptance threshold is 0.00001 mm³ per solid, applied to the sum of cuts in both directions. The volume test is a CAD comparison only.
* The drawing script reads the STEP geometry again with CadQuery. It verifies the six floors and reopens the DXF to check eight contours, four dimensions and 18 inspection locations. The process plan shows the base before drilling. The temporary gap on sheet 2 makes both parts visible.
* The film starts with the nominal section and then compares separate static cases. [frames.csv](frames.csv) gives the frame ranges. At 15 frames per second, the three stops are frames 141, 188 and 275 counting from zero. Each uses the middle of its display interval. Values of R are 10, 11 and 20 µm. There is no physical time axis.

## References and next test

See [Mortensen, Okkels and Bruus](https://arxiv.org/pdf/physics/0412015#page=2) for the rectangular solution, [ASME Y14.5](https://www.asme.org/codes-standards/find-codes-standards/y14-5-dimensioning-tolerancing) for drawing conventions and [ILAC G8](https://ilac.org/latest_ilac_news/revised-ilac-g8-published/) for context on decision rules. The specific values, arithmetic bounds and trial procedure belong to this example. A qualified measurement plan must establish actual errors. Check width and depth along every trial passage before and after joining and measure all six branch flows, driving pressures and water temperature. Confirm joining and sealing independently.
