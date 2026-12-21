# Marina Coast Water District: water-use objective exhibit and Plan tools

A single-page, self-contained exhibit prepared by CHIRESEARCH TECHNOLOGIES, LLC for Marina Coast Water District's Water Conservation Program Plan RFP (December 2026).

Open `index.html` in any browser. It contains:

- **Three working Plan tools** that recalculate in the page (nothing is sent anywhere):
  - Objective workbook (Task A): re-run the urban water use objective under the 2025, 2030, 2035 and 2040 standards. Defaults reproduce the State's FY2024-25 figure of 1,019.4 MG. Includes a CSV download of the District's reported components.
  - CII classification pace planner (early compliance memo, Task B): monthly targets to classify every CII account by June 30, 2027.
  - Cost-per-acre-foot calculator (Task C): present-value cost over present-value water saved. Its default inputs are placeholders, not District program data.
- **The analysis**: use against the objective, a statewide comparison, margins under tightening standards, the landscape-measurement exclusion, CII classification progress and real water loss.

## Data
California DWR and State Water Resources Control Board, "Urban Water Use Objectives - Compiled Report Data," data.ca.gov (FY2024-25 resources updated June 3, 2026). Marina Coast Water District organization ID 1547. Standards and dates are from Cal. Code Regs., tit. 23, section 965 and following, and the Board's August 2025 FAQ.

## Reproduce
`method/exhibit_data.py <folder with the data.ca.gov CSVs> [output.json]` regenerates `method/exhibit.json`, the figures used on the page. Requires Python 3 and pandas.

All figures come from State-published supplier reports; none come from District billing records.
