"""
Company Search Prompts Module
Contains prompt generation functions for company information search
"""
from fastapi import HTTPException
import logging

# Configure logging
try:
    logger = logging.getLogger(__name__)
except Exception as e:
    print(f"Warning: Failed to configure logging: {e}")
    logger = None

def create_company_search_prompt(company_name: str) -> str:
    """
    Generates a detailed prompt for GPT-4o Search Preview to find company information.
    """
    return f"""
   **Important Instructions:**
        - Be exhaustive in each category — aim to maximize completeness without repetition. Each field should contain rich detail, not short or generic descriptions.
        
        **Note on Missing Fields:** If any field appears to be missing or incomplete in the initial search results, additional information may be available on [researchandmarkets.com](https://www.researchandmarkets.com). This website contains comprehensive market research reports, drug pipeline information, and detailed pharmaceutical data that can supplement missing information.

        Search only the most recent, authoritative sources, including but not limited to:

        - [FDA.gov](https://www.fda.gov)
        - [EMA.europa.eu](https://www.ema.europa.eu)
        - [PubMed (NCBI)](https://pubmed.ncbi.nlm.nih.gov)
        - [ClinicalTrials.gov](https://clinicaltrials.gov)
        - [NIH Drug Portal](https://druginfo.nlm.nih.gov)
        - [DailyMed (US labels)](https://dailymed.nlm.nih.gov)
        - [RxList](https://www.rxlist.com)
        - [Drugs.com](https://www.drugs.com)
        - [Medicines.org.uk](https://www.medicines.org.uk/emc)
        - [researchandmarkets.com](https://www.researchandmarkets.com) - For comprehensive market research, drug pipeline data, and detailed pharmaceutical information
        - Official pharmaceutical company websites (e.g., GSK, Pfizer, J&J, Novartis)
        - Peer-reviewed journals (via PubMed Central or open access)

    Search for comprehensive information about the pharmaceutical or biotech company "{company_name}" and its drug portfolio.
    
    Provide the following details in separate markdown tables:
    
    ### 1. Drugs with Potential for Transmucosal/Transdermal Delivery
    Columns:
    | Drugs | Formulations | Investigational Formulations |  Bioavailability & Dosage (each formulation) |  PK Challenges | Opportunities (transmucosal/transdermal) | Market Size (Global, US, EU) |
    
    ### 2. API and Drug Product Manufacturers & Formulations
    Columns:
    | Drug Name | API Manufacturers | Drug Product Manufacturers | Formulations |
    
    ### 3. Revenue & Market Potential
    Columns:
    | Drug Name | Global Revenue (Most Recent Year) | U.S. Revenue (Most Recent Year) | Europe Revenue (Most Recent Year) | Primary Indications | Reformulation Potential |
    
    ### 4. Pharmaceuticals Drug Profile Summary
    Columns:
    | Drug |  Current Formulations | Bioavailability | Half-life | Molecular Weight | Market Size (Est.) | Reformulation Opportunity |

    ### 5. Current Clinical Trials
    Columns:
    | Drug | Trial ID | Condition | Intervention | Dosage Form | Formulation | Daily Dosage | Company | Purpose | Status | Location |
    
    **MANDATORY OUTPUT REQUIREMENTS**  
        - **Make sure to generate all mention tables.**
        - Output must consist of **exactly five markdown tables**, each preceded by a bold header (e.g., `**1. Drug Delivery Potential**`).  
        - Tables must be **densely populated** with exhaustive, non-generic, *multi-value* entries (not brief single-line descriptions).  
        - Absolutely **no paragraphs, no summaries, no bullet points, no narrative text** outside the tables.  
        - **Do not repeat data across tables.**  
        - If a data point is not easily available from one source, **perform multi-source lookup** (FDA, EMA, PubMed, ClinicalTrials.gov, RxList, Medicines.org.uk, researchandmarkets.com, official company websites) to fill the gap.  
        - Always **list multiple data points per field** (e.g., ≥3 formulations, ≥2 clinical trials, ≥2 manufacturers, categorized side-effects, multiple interactions, etc.) to match the richness of an original scientific report.  
        - Source citation (e.g., `[FDA.gov, 2025]`) must appear **at the bottom of each table**.  
        - Do **not** use placeholders like "No data available". Search deeper instead.
        - Add urls from which the data is fetched in the output.

    Only use sources with clear regulatory, clinical, or pharmacological authority.
    - Focus on the most current data from 2023–2025
    - Your output must include exactly **five markdown tables**, with headers and rows clearly separated using `|` and `---`
    - All fields must be populated with factual data. If a field appears incomplete in public datasets, consult multiple sources (e.g., official prescribing information, SmPCs, clinical trial records, researchandmarkets.com reports) to extract missing values
    - Do not include any paragraphs, bullet points, summaries, or non-table content
    - Each table must have a bold markdown header (e.g., **1. Drug Delivery Potential**)

    **Instructions for GPT-4o:**
    - The output must only contain the markdown tables as specified above.
    - Do not include any narrative text, introduction, or conclusion.
    - Fill in all cells with the most accurate, recent, and publicly available information.
    - If a specific piece of information is not available, write "N/A" in that cell.
    - All content should be directly formatted as markdown tables, nothing else.
    - Fill in each table with real, up-to-date data from authoritative medical sources; do not write "No data available" — instead, search reputable databases (e.g., FDA, EMA, PubMed, ClinicalTrials.gov, company websites) to find accurate information for every field
    - Do not repeat the same content across tables
    - Always include sources at the bottom of each table (e.g., [FDA.gov, 2025])
    - Do not use generic phrases like "No data available" or cite non-authoritative sources. Use trusted sources such as ClinicalTrials.gov, FDA.gov, EMA.europa.eu, PubMed, company R&D pipelines, and national drug formularies.
    """

def create_company_market_analysis_prompt(company_name: str) -> str:
    """
    Generates a detailed prompt for GPT-4o Search Preview to find company market intelligence.
    """
    return f"""
   **Important Instructions:**
        - Be exhaustive in each category — aim to maximize completeness without repetition. Each field should contain rich detail, not short or generic descriptions.
        
        **Note on Missing Fields:** If any field appears to be missing or incomplete in the initial search results, additional information may be available on [researchandmarkets.com](https://www.researchandmarkets.com). This website contains comprehensive market research reports, drug pipeline information, and detailed pharmaceutical data that can supplement missing information.

        Search only the most recent, authoritative sources, including but not limited to:

        - [FDA.gov](https://www.fda.gov)
        - [EMA.europa.eu](https://www.ema.europa.eu)
        - [PubMed (NCBI)](https://pubmed.ncbi.nlm.nih.gov)
        - [ClinicalTrials.gov](https://clinicaltrials.gov)
        - [NIH Drug Portal](https://druginfo.nlm.nih.gov)
        - [DailyMed (US labels)](https://dailymed.nlm.nih.gov)
        - [RxList](https://www.rxlist.com)
        - [Drugs.com](https://www.drugs.com)
        - [Medicines.org.uk](https://www.medicines.org.uk/emc)
        - [researchandmarkets.com](https://www.researchandmarkets.com) - For comprehensive market research, drug pipeline data, and detailed pharmaceutical information
        - Official pharmaceutical company websites (e.g., GSK, Pfizer, J&J, Novartis)
        - Peer-reviewed journals (via PubMed Central or open access)

    Search for comprehensive market intelligence about the pharmaceutical or biotech company "{company_name}" and its market position.
    
    Provide the following details in separate markdown tables:
    
    ### 1. Market Position & Competitive Landscape
    Columns:
    | Market Segment | Company Position | Key Competitors | Market Share (%) | Revenue (Most Recent Year) | Growth Rate (%) | Competitive Advantages |
    
    ### 2. Drug Portfolio Market Analysis
    Columns:
    | Drug Name | Therapeutic Area | Market Size (Global) | Market Share | Revenue Contribution | Patent Status | Generic Competition |
    
    ### 3. Pipeline & Development Status
    Columns:
    | Drug Candidate | Indication | Development Phase | Expected Launch | Market Potential | Investment Required | Risk Assessment |
    
    ### 4. Geographic Market Presence
    Columns:
    | Region/Country | Market Presence | Revenue | Market Share | Regulatory Status | Key Partnerships | Market Entry Strategy |

    ### 5. Strategic Initiatives & Partnerships
    Columns:
    | Initiative Type | Partner/Description | Investment Amount | Expected Outcome | Timeline | Risk Factors | Market Impact |
    
    **MANDATORY OUTPUT REQUIREMENTS**  
        - **Make sure to generate all mention tables.**
        - Output must consist of **exactly five markdown tables**, each preceded by a bold header (e.g., `**1. Market Position**`).  
        - Tables must be **densely populated** with exhaustive, non-generic, *multi-value* entries (not brief single-line descriptions).  
        - Absolutely **no paragraphs, no summaries, no bullet points, no narrative text** outside the tables.  
        - **Do not repeat data across tables.**  
        - If a data point is not easily available from one source, **perform multi-source lookup** (FDA, EMA, PubMed, ClinicalTrials.gov, RxList, Medicines.org.uk, researchandmarkets.com, official company websites) to fill the gap.  
        - Always **list multiple data points per field** (e.g., ≥3 market segments, ≥2 competitors, ≥2 partnerships, etc.) to match the richness of an original market research report.  
        - Source citation (e.g., `[FDA.gov, 2025]`) must appear **at the bottom of each table**.  
        - Do **not** use placeholders like "No data available". Search deeper instead.
        - Don't add urls in the output.

    Only use sources with clear regulatory, clinical, or market research authority.
    - Focus on the most current data from 2023–2025
    - Your output must include exactly **five markdown tables**, with headers and rows clearly separated using `|` and `---`
    - All fields must be populated with factual data. If a field appears incomplete in public datasets, consult multiple sources (e.g., official company reports, market research reports, financial statements, researchandmarkets.com reports) to extract missing values
    - Do not include any paragraphs, bullet points, summaries, or non-table content
    - Each table must have a bold markdown header (e.g., **1. Market Position**)

    **Instructions for GPT-4o:**
    - The output must only contain the markdown tables as specified above.
    - Do not include any narrative text, introduction, or conclusion.
    - Fill in all cells with the most accurate, recent, and publicly available information.
    - If a specific piece of information is not available, write "N/A" in that cell.
    - All content should be directly formatted as markdown tables, nothing else.
    - Fill in each table with real, up-to-date data from authoritative market research sources; do not write "No data available" — instead, search reputable databases (e.g., FDA, EMA, PubMed, ClinicalTrials.gov, company websites, market research reports) to find accurate information for every field
    - Do not repeat the same content across tables
    - Always include sources at the bottom of each table (e.g., [FDA.gov, 2025])
    - Do not use generic phrases like "No data available" or cite non-authoritative sources. Use trusted sources such as ClinicalTrials.gov, FDA.gov, EMA.europa.eu, PubMed, company R&D pipelines, and market research databases.
    """

def create_company_formulation_analysis_prompt(company_name: str) -> str:
    """
    Generates a detailed prompt for GPT-4o Search Preview to find company formulation analysis.
    """
    return f"""
   **Important Instructions:**
        - Be exhaustive in each category — aim to maximize completeness without repetition. Each field should contain rich detail, not short or generic descriptions.
        
        **Note on Missing Fields:** If any field appears to be missing or incomplete in the initial search results, additional information may be available on [researchandmarkets.com](https://www.researchandmarkets.com). This website contains comprehensive market research reports, drug pipeline information, and detailed pharmaceutical data that can supplement missing information.

        Search only the most recent, authoritative sources, including but not limited to:

        - [FDA.gov](https://www.fda.gov)
        - [EMA.europa.eu](https://www.ema.europa.eu)
        - [PubMed (NCBI)](https://pubmed.ncbi.nlm.nih.gov)
        - [ClinicalTrials.gov](https://clinicaltrials.gov)
        - [NIH Drug Portal](https://druginfo.nlm.nih.gov)
        - [DailyMed (US labels)](https://dailymed.nlm.nih.gov)
        - [RxList](https://www.rxlist.com)
        - [Drugs.com](https://www.drugs.com)
        - [Medicines.org.uk](https://www.medicines.org.uk/emc)
        - [researchandmarkets.com](https://www.researchandmarkets.com) - For comprehensive market research, drug pipeline data, and detailed pharmaceutical information
        - Official pharmaceutical company websites (e.g., GSK, Pfizer, J&J, Novartis)
        - Peer-reviewed journals (via PubMed Central or open access)

    Search for comprehensive formulation analysis about the pharmaceutical or biotech company "{company_name}" and its drug formulations.
    
    Provide the following details in separate markdown tables:
    
    ### 1. Current Drug Formulations Portfolio
    Columns:
    | Drug Name | Dosage Forms | Strengths | Excipients | Manufacturing Process | Stability Profile | Bioavailability |
    
    ### 2. Formulation Technologies & Platforms
    Columns:
    | Technology Platform | Drug Applications | Advantages | Limitations | Patent Status | Manufacturing Complexity | Cost Considerations |
    
    ### 3. Novel Formulation Development
    Columns:
    | Drug Candidate | Novel Formulation Type | Target Indication | Development Stage | Expected Benefits | Technical Challenges | Regulatory Considerations |
    
    ### 4. Manufacturing & Supply Chain
    Columns:
    | Manufacturing Site | Capacity | Technology | Quality Systems | Supply Chain Partners | Regulatory Compliance | Geographic Distribution |

    ### 5. Formulation Innovation & R&D
    Columns:
    | R&D Focus Area | Investment | Key Personnel | Collaborations | Expected Outcomes | Timeline | Competitive Position |
    
    **MANDATORY OUTPUT REQUIREMENTS**  
        - **Make sure to generate all mention tables.**
        - Output must consist of **exactly five markdown tables**, each preceded by a bold header (e.g., `**1. Current Formulations**`).  
        - Tables must be **densely populated** with exhaustive, non-generic, *multi-value* entries (not brief single-line descriptions).  
        - Absolutely **no paragraphs, no summaries, no bullet points, no narrative text** outside the tables.  
        - **Do not repeat data across tables.**  
        - If a data point is not easily available from one source, **perform multi-source lookup** (FDA, EMA, PubMed, ClinicalTrials.gov, RxList, Medicines.org.uk, researchandmarkets.com, official company websites) to fill the gap.  
        - Always **list multiple data points per field** (e.g., ≥3 dosage forms, ≥2 manufacturing sites, ≥2 R&D areas, etc.) to match the richness of an original formulation research report.  
        - Source citation (e.g., `[FDA.gov, 2025]`) must appear **at the bottom of each table**.  
        - Do **not** use placeholders like "No data available". Search deeper instead.
        - Don't add urls in the output.

    Only use sources with clear regulatory, clinical, or pharmaceutical authority.
    - Focus on the most current data from 2023–2025
    - Your output must include exactly **five markdown tables**, with headers and rows clearly separated using `|` and `---`
    - All fields must be populated with factual data. If a field appears incomplete in public datasets, consult multiple sources (e.g., official prescribing information, SmPCs, clinical trial records, researchandmarkets.com reports) to extract missing values
    - Do not include any paragraphs, bullet points, summaries, or non-table content
    - Each table must have a bold markdown header (e.g., **1. Current Formulations**)

    **Instructions for GPT-4o:**
    - The output must only contain the markdown tables as specified above.
    - Do not include any narrative text, introduction, or conclusion.
    - Fill in all cells with the most accurate, recent, and publicly available information.
    - If a specific piece of information is not available, write "N/A" in that cell.
    - All content should be directly formatted as markdown tables, nothing else.
    - Fill in each table with real, up-to-date data from authoritative pharmaceutical sources; do not write "No data available" — instead, search reputable databases (e.g., FDA, EMA, PubMed, ClinicalTrials.gov, company websites) to find accurate information for every field
    - Do not repeat the same content across tables
    - Always include sources at the bottom of each table (e.g., [FDA.gov, 2025])
    - Do not use generic phrases like "No data available" or cite non-authoritative sources. Use trusted sources such as ClinicalTrials.gov, FDA.gov, EMA.europa.eu, PubMed, company R&D pipelines, and national drug formularies.
    """

def create_company_pharmacokinetic_analysis_prompt(company_name: str) -> str:
    """
    Generates a detailed prompt for GPT-4o Search Preview to find company pharmacokinetic analysis.
    """
    return f"""
   **Important Instructions:**
        - Be exhaustive in each category — aim to maximize completeness without repetition. Each field should contain rich detail, not short or generic descriptions.
        
        **Note on Missing Fields:** If any field appears to be missing or incomplete in the initial search results, additional information may be available on [researchandmarkets.com](https://www.researchandmarkets.com). This website contains comprehensive market research reports, drug pipeline information, and detailed pharmaceutical data that can supplement missing information.

        Search only the most recent, authoritative sources, including but not limited to:

        - [FDA.gov](https://www.fda.gov)
        - [EMA.europa.eu](https://www.ema.europa.eu)
        - [PubMed (NCBI)](https://pubmed.ncbi.nlm.nih.gov)
        - [ClinicalTrials.gov](https://clinicaltrials.gov)
        - [NIH Drug Portal](https://druginfo.nlm.nih.gov)
        - [DailyMed (US labels)](https://dailymed.nlm.nih.gov)
        - [RxList](https://www.rxlist.com)
        - [Drugs.com](https://www.drugs.com)
        - [Medicines.org.uk](https://www.medicines.org.uk/emc)
        - [researchandmarkets.com](https://www.researchandmarkets.com) - For comprehensive market research, drug pipeline data, and detailed pharmaceutical information
        - Official pharmaceutical company websites (e.g., GSK, Pfizer, J&J, Novartis)
        - Peer-reviewed journals (via PubMed Central or open access)

    Search for comprehensive pharmacokinetic analysis about the pharmaceutical or biotech company "{company_name}" and its drug PK/PD profiles.
    
    Provide the following details in separate markdown tables:
    
    ### 1. Drug PK/PD Profiles
    Columns:
    | Drug Name | Absorption | Distribution | Metabolism | Excretion | Half-life | Bioavailability | Drug Interactions |
    
    ### 2. Clinical PK Studies & Data
    Columns:
    | Drug | Study Type | Population | Key PK Parameters | Variability Factors | Clinical Implications | Regulatory Status |
    
    ### 3. PK/PD Modeling & Simulations
    Columns:
    | Drug Candidate | Model Type | Target Population | Key Parameters | Validation Status | Clinical Applications | Regulatory Considerations |
    
    ### 4. Drug-Drug Interactions & Safety
    Columns:
    | Drug | Interacting Drugs | Mechanism | Clinical Significance | Management Strategy | Monitoring Requirements | Risk Assessment |

    ### 5. PK Optimization & Formulation Impact
    Columns:
    | Drug | Formulation Type | PK Enhancement | Clinical Benefits | Development Stage | Regulatory Pathway | Market Potential |
    
    **MANDATORY OUTPUT REQUIREMENTS**  
        - **Make sure to generate all mention tables.**
        - Output must consist of **exactly five markdown tables**, each preceded by a bold header (e.g., `**1. PK/PD Profiles**`).  
        - Tables must be **densely populated** with exhaustive, non-generic, *multi-value* entries (not brief single-line descriptions).  
        - Absolutely **no paragraphs, no summaries, no bullet points, no narrative text** outside the tables.  
        - **Do not repeat data across tables.**  
        - If a data point is not easily available from one source, **perform multi-source lookup** (FDA, EMA, PubMed, ClinicalTrials.gov, RxList, Medicines.org.uk, researchandmarkets.com, official company websites) to fill the gap.  
        - Always **list multiple data points per field** (e.g., ≥3 PK parameters, ≥2 drug interactions, ≥2 clinical studies, etc.) to match the richness of an original PK research report.  
        - Source citation (e.g., `[FDA.gov, 2025]`) must appear **at the bottom of each table**.  
        - Do **not** use placeholders like "No data available". Search deeper instead.
        - Don't add urls in the output.

    Only use sources with clear regulatory, clinical, or pharmacological authority.
    - Focus on the most current data from 2023–2025
    - Your output must include exactly **five markdown tables**, with headers and rows clearly separated using `|` and `---`
    - All fields must be populated with factual data. If a field appears incomplete in public datasets, consult multiple sources (e.g., official prescribing information, SmPCs, clinical trial records, researchandmarkets.com reports) to extract missing values
    - Do not include any paragraphs, bullet points, summaries, or non-table content
    - Each table must have a bold markdown header (e.g., **1. PK/PD Profiles**)

    **Instructions for GPT-4o:**
    - The output must only contain the markdown tables as specified above.
    - Do not include any narrative text, introduction, or conclusion.
    - Fill in all cells with the most accurate, recent, and publicly available information.
    - If a specific piece of information is not available, write "N/A" in that cell.
    - All content should be directly formatted as markdown tables, nothing else.
    - Fill in each table with real, up-to-date data from authoritative medical sources; do not write "No data available" — instead, search reputable databases (e.g., FDA, EMA, PubMed, ClinicalTrials.gov, company websites) to find accurate information for every field
    - Do not repeat the same content across tables
    - Always include sources at the bottom of each table (e.g., [FDA.gov, 2025])
    - Do not use generic phrases like "No data available" or cite non-authoritative sources. Use trusted sources such as ClinicalTrials.gov, FDA.gov, EMA.europa.eu, PubMed, company R&D pipelines, and national drug formularies.
    """
