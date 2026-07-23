# PDF Bibliographic Analyzer

<p align="center">
<img src="figures/1.png" width="900">
</p>


![Python](https://img.shields.io/badge/Language-Python-3776AB?style=for-the-badge&logo=python&logoColor=white)
![Text Mining](https://img.shields.io/badge/Area-Text%20Mining-blue?style=for-the-badge)
![Streamlit](https://img.shields.io/badge/Framework-Streamlit-FF4B4B?style=for-the-badge&logo=streamlit&logoColor=white)
![PDF](https://img.shields.io/badge/Input-PDF-orange?style=for-the-badge)
![Status](https://img.shields.io/badge/Status-Completed-success?style=for-the-badge)

A Python application for automatically extracting, validating, and analyzing bibliographic references from academic PDF documents using text mining, regular expressions, and natural language processing techniques.

---

# Overview

Academic document review often requires manually verifying that every citation has a corresponding bibliographic reference and vice versa. This process is repetitive, time-consuming, and prone to human error.

This project automates the bibliographic analysis of research protocols in PDF format by extracting references, identifying in-text citations, validating citation-reference consistency, and generating structured reports for further analysis.

The application was developed as a research project during the Master's program in Data Science.

---

# Objectives

- Automatically extract text from PDF documents.
- Separate the document into body and bibliography.
- Detect APA-style in-text citations.
- Process and structure bibliographic references.
- Match citations against references.
- Detect orphan citations.
- Export structured results to Excel.
- Provide an interactive interface for end users.

---

# Features

- PDF text extraction
- Automatic bibliography detection
- APA citation recognition
- Bibliographic metadata extraction
- Citation-reference validation
- Citation frequency counting
- Detection of missing references
- DOI and URL extraction
- Excel report generation
- Interactive Streamlit application

---

# Methodology

The processing pipeline consists of the following stages:

1. PDF text extraction
2. Document segmentation
3. Bibliographic reference processing
4. Citation detection using Regular Expressions
5. Metadata extraction
6. Citation-reference matching
7. Excel report generation

---

# Technologies

- Python
- Streamlit
- PyMuPDF
- Regular Expressions (re & regex)
---

# Results

The system automatically:

- Extracts bibliographic references from academic PDFs.
- Detects narrative and parenthetical APA citations.
- Counts how many times each reference is cited.
- Identifies references that are never cited.
- Detects citations without a corresponding bibliographic reference.
- Structures bibliographic metadata into tabular form.
- Exports results to Excel for further analysis.

---

# Application



## Example Dashboard

<p align="center">
<img src="figures/2.png" width="900">
</p>

---

## Excel Output

<p align="center">
<img src="figures/3.png" width="900">
</p>

---

# Research Paper

The complete methodology and implementation details are available in:

📄 **paper/bibliographic_text_mining.pdf**

---