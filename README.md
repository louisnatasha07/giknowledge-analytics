# GIKnowledge Building 2025 — Data Analytics Dashboard

An end-to-end data analytics project focused on exploring registration
patterns, participant demographics, program satisfaction, and qualitative
feedback from the GIKnowledge Building 2025 program.

This project integrates quantitative analysis, qualitative text mining,
mixed methods, and interactive data visualization to support
evidence-based program evaluation.

## Live Dashboard

[Access Interactive Dashboard](https://giknowledge-analytics.streamlit.app/)

## Project Overview

GIKnowledge Building is a competency development program designed to
strengthen students' technical and interpersonal skills in response
to industry needs.

This project analyzes applicant, participant, and evaluation data
to identify opportunities for improving program delivery,
participant engagement, and future outreach strategies.

### Project Objectives

- Analyze applicant and participant demographics.
- Identify registration trends and peak registration periods.
- Evaluate participant satisfaction across multiple dimensions.
- Identify recurring themes in participant feedback.
- Integrate quantitative and qualitative findings.
- Provide actionable recommendations for future programs.
- Develop an accessible interactive dashboard.

## Dataset Overview

| Dataset | Original Records | Cleaned Records |
|---|---:|---:|
| Applicants | 408 | 408 |
| Participants | 222 | 222 |
| Program Evaluation | 199 | 196 |

Three completely empty evaluation records were removed during
data preprocessing.

Identical participant profiles were retained because the source
dataset does not provide unique participant identifiers.

## Dashboard Features

### 1. Executive Overview

Provides a high-level summary of program performance.

- Dynamic KPI cards
- Interactive demographic filters
- Registration trends
- Satisfaction indicators
- Program impact indicators
- Dynamic key insights

### 2. Applicant Analytics

Explores applicant characteristics and registration behavior.

- Gender distribution
- University representation
- Education levels
- Estimated enrollment cohorts
- Faculty and study program distribution
- Daily and cumulative registration trends
- Registration heatmap
- Multiple-response information channel analysis

### 3. Participant Analytics

Examines participant composition and institutional representation.

- Participant demographics
- University distribution
- Estimated education levels
- Estimated enrollment cohorts
- Academic status
- Applicant and participant comparisons

### 4. Program Evaluation

Integrates three analytical approaches.

#### Quantitative Analysis

- Descriptive statistics
- Frequency distribution
- Customer Satisfaction Score (CSAT)
- Likert scale distribution
- Program impact indicators
- Recommendation rate
- Interactive survey question explorer

#### Qualitative Analysis

- Indonesian text preprocessing
- Text normalization
- Stopword removal
- Stemming
- Word frequency analysis
- TF-IDF
- Bigram analysis
- Word cloud visualization
- Keyword-based thematic categorization

#### Mixed Methods

- Satisfaction group segmentation
- Feedback themes by satisfaction level
- Theme and satisfaction heatmaps
- Negative satisfaction analysis
- Quantitative and qualitative joint displays
- Program improvement recommendations

## Key Findings

| Indicator | Result |
|---|---:|
| Total Applicants | 408 |
| Total Participants | 222 |
| Survey Responses | 196 |
| Average Satisfaction | 4.24 / 5 |
| High Satisfaction | 74.49% |
| Positive Recommendation Rate | 74.49% |
| Mentor Satisfaction | 89.80% |
| Learning Method Satisfaction | 86.73% |
| Learning Material Satisfaction | 85.71% |
| Facilities Satisfaction | 83.67% |
| Program Team Satisfaction | 83.67% |

### Registration Behavior

A total of 137 applications were recorded on July 20, 2025,
representing approximately 33.6% of all registration records.

This concentration suggests an opportunity to evaluate
registration reminder strategies and communication timing.

### Institutional Representation

Applicants from Universitas Gadjah Mada represented 88.24%
of registration records and 94.14% of participant records.

The difference highlights an opportunity to investigate
external university outreach and participation barriers.

### Information Channels

Instagram GIK UGM was mentioned by 271 applicants,
representing approximately 66.4% of all applicants.

Multiple information channels could be reported by
a single applicant.

### Program Satisfaction

Mentor performance achieved the highest satisfaction score,
with 89.80% of respondents reporting positive satisfaction.

Facilities and program team support received the lowest
positive satisfaction percentages among the five evaluated
dimensions, both at 83.67%.

### Participant Feedback

Initial automated thematic categorization identified
three frequently mentioned themes.

| Theme | Respondents |
|---|---:|
| Learning Materials and Relevance | 44 |
| Practical Learning and Interactivity | 43 |
| Schedule and Duration | 40 |

These findings are based on keyword matching and require
manual contextual validation.

## Technology Stack

| Category | Technologies |
|---|---|
| Programming Language | Python |
| Data Processing | Pandas, NumPy |
| Statistical Analysis | Pandas, NumPy |
| Data Visualization | Plotly, Matplotlib, Seaborn |
| Natural Language Processing | Sastrawi, Scikit-learn |
| Text Visualization | WordCloud |
| Dashboard Framework | Streamlit |
| Development Environment | Visual Studio Code |
| Version Control | Git, GitHub |
| Deployment Target | Streamlit Community Cloud |

## Project Structure

```text
giknowledge-analytics/
│
├── .streamlit/
│   └── config.toml
│
├── asset/
│
├── data/
│   ├── raw/
│   └── processed/
│
├── output/
│   ├── eda/
│   ├── quantitative/
│   ├── qualitative/
│   └── mixed_methods/
│
├── script/
│   ├── 01_data_cleaning.py
│   ├── 02_exploratory_analysis.py
│   ├── 03_quantitative_analysis.py
│   ├── 04_qualitative_analysis.py
│   └── 05_mixed_methods.py
│
├── page/
│   ├── 01_Applicants.py
│   ├── 02_Participants.py
│   └── 03_Evaluation.py
│
├── utils/
│   ├── data_loader.py
│   ├── filters.py
│   ├── revisi.py
│   └── style.py
│
├── app.py
├── requirements.txt
├── requirements-analysis.txt
├── .gitignore
└── README.md
```

## Analytical Workflow

```mermaid
flowchart TD
    A[Raw Dataset] --> B[Data Understanding]
    B --> C[Data Quality Assessment]
    C --> D[Data Cleaning]
    D --> E[Exploratory Data Analysis]
    E --> F[Quantitative Analysis]
    E --> G[Qualitative Analysis]
    F --> H[Mixed Methods Analysis]
    G --> H
    H --> I[Interactive Dashboard]
    I --> J[Insights and Recommendations]
```

## Installation

### 1. Clone the Repository

```bash
git clone https://github.com/YOUR_USERNAME/giknowledge-analytics.git
cd giknowledge-analytics
```

### 2. Create a Virtual Environment

```bash
python -m venv .venv
```

Activate the virtual environment on Windows PowerShell.

```powershell
.\.venv\Scripts\Activate.ps1
```

### 3. Install Dashboard Dependencies

```bash
python -m pip install -r requirements.txt
```

To reproduce the complete analytical workflow, install the
additional analysis dependencies.

```bash
python -m pip install -r requirements-analysis.txt
```

### 4. Prepare the Dataset

Place the authorized source workbook in the following directory.

```text
data/raw/MASTER DATA - GIKNOWLEDGE BUILDING 2025.xlsx
```

The original dataset is excluded from the public repository
to protect participant confidentiality.

### 5. Run the Analytical Pipeline

```bash
python script/01_data_cleaning.py
python script/02_exploratory_analysis.py
python script/03_quantitative_analysis.py
python script/04_qualitative_analysis.py
python script/05_mixed_methods.py
```

### 6. Launch the Dashboard

```bash
python -m streamlit run app.py
```

Open the application in your browser.

```text
http://localhost:8501
```

## Methodology

### Data Cleaning

The preprocessing workflow includes:

- Missing value assessment
- Duplicate profile assessment
- University name standardization
- Gender category standardization
- Education level normalization
- Timestamp transformation
- Likert scale encoding
- Open-ended response preprocessing

### Customer Satisfaction Score

CSAT is calculated as follows:

```text
CSAT = (Satisfied + Very Satisfied) / Valid Responses × 100%
```

### Composite Satisfaction Score

The composite satisfaction score is calculated using the
unweighted average of five satisfaction dimensions.

1. Mentor performance
2. Learning methods
3. Learning materials
4. Facilities
5. Program team support

Only responses with complete scores across all five
dimensions are included in the composite score.

| Category | Composite Score |
|---|---|
| High | 4.00–5.00 |
| Moderate | 3.00–<4.00 |
| Low | 1.00–<3.00 |

These thresholds are analytical definitions used in this project.

### Qualitative Analysis

Open-ended responses are processed using Indonesian
language preprocessing techniques and keyword-based
thematic categorization.

A single respondent may contribute to multiple themes.
Consequently, thematic percentages may exceed 100%.

### Mixed Methods Analysis

Quantitative satisfaction scores and qualitative feedback
are linked within the same evaluation response.

The analysis explores relationships between satisfaction
levels and recurring feedback themes without establishing
causal relationships.

## Data Limitations

- The datasets do not contain shared unique individual identifiers.
- Applicant and participant comparisons are aggregate comparisons.
- Enrollment cohorts are estimated from semester information.
- Participant education levels are partially inferred from
  study program labels.
- Identical demographic profiles may represent different individuals.
- Automated thematic categorization requires contextual validation.
- Small satisfaction groups should be interpreted cautiously.
- Program impact indicators represent self-reported perceptions.

## Data Privacy

The original workbook, individual survey responses,
and private analytical outputs are excluded from version control.

Access to source data is required to reproduce the complete
local analytical workflow.

Public deployment requires a privacy-reviewed dataset
or an appropriately secured data source.

## Author

**Louis Natasha Voudy**

Data Analytics | Data Visualization | Business Intelligence

## Disclaimer

This project is an independent analytical case study developed
for assessment and portfolio purposes.

It does not represent an official dashboard or publication
of Universitas Gadjah Mada or GIK UGM.
