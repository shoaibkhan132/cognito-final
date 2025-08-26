"""
Drug Search Prompts Module
Contains prompt generation functions for drug information search
"""
from fastapi import HTTPException
import logging

# Configure logging
try:
    logger = logging.getLogger(__name__)
except Exception as e:
    print(f"Warning: Failed to configure logging: {e}")
    logger = None

def create_drug_search_prompt(drug_name: str, include_dosage: bool = True, include_side_effects: bool = True, include_interactions: bool = False) -> str: 
    """Create a comprehensive prompt for drug information search"""
    try:
        base_prompt = f"""
        You are right, the previous prompt led to a redundant table structure where both "Current Formulation" and "Investigational Formulation" were populated in the same row, which is not ideal for the data format you're trying to achieve.

To fix this, the prompt needs to be modified to be more explicit about how the table should be populated. The key is to instruct the AI to create separate rows for different types of formulations, so a single row does not contain both "Current" and "Investigational" data.

Here is the updated prompt with the correction. The change is focused on the instructions for the AI on how to format the table content.

Updated Drug Search Prompt
Search for comprehensive information about the drug "{drug_name}" and provide detailed, accurate information from authoritative medical sources.

Please provide the following information in a structured format:

1.  **Basic Information:**
    - Official drug name
    - Generic name (if applicable)
    - Common brand names
    - Drug classification/category

2.  **Medical Information:**
    - Primary indications (what conditions it treats)
    - Mechanism of action (how it works)
    - Therapeutic category

3.  **Regulatory Information:**
    - FDA approval status
    - Available formulations (tablets, injection, etc.)
    - Prescription vs OTC status
4.  **Dosage Information:**
    - Typical adult dosage
    - Pediatric dosage (if applicable)
    - Administration route
    - Frequency of administration

5.  **Safety Information:**
    - Common side effects
    - Serious/rare side effects
    - Contraindications
    - Important warnings and precautions

6.  **Drug Interactions:**
    - Major drug interactions
    - Food interactions
    - Alcohol interactions
**Important Instructions:**
- Be exhaustive in each category — aim to maximize completeness without repetition. Each field should contain rich detail, not short or generic descriptions.
 
**Note on Missing Fields:** If any field appears to be missing or incomplete in the initial search results, additional information may be available on [researchandmarkets.com](https://www.researchandmarkets.com). This website contains comprehensive market research reports, drug pipeline information, and detailed pharmaceutical data that can supplement missing information. **If data is not publicly available but is known to exist on a subscription or paid service like researchandmarkets.com or PharmaCircle, explicitly state that it is not publicly available but can be found on that specific source.**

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
- [GoodRx](https://www.goodrx.com) - For drug pricing, coupons, and comprehensive drug information
- [PharmaCircle](https://www.pharmacircle.com) - For pharmaceutical industry data, drug pipeline information, and market intelligence
- [researchandmarkets.com](https://www.researchandmarkets.com) - For comprehensive market research, drug pipeline data, and detailed pharmaceutical information
- Official pharmaceutical company websites (e.g., GSK, Pfizer, J&J, Novartis)
- Peer-reviewed journals (via PubMed Central or open access)

Only use sources with clear regulatory, clinical, or pharmacological authority.
- Focus on the most current data from 2023–2025
- Your output must include exactly **six markdown tables**, with headers and rows clearly separated using `|` and `---`
- Add urls from which the data is fetched in the output.
-All fields must be populated with factual data. If a field appears incomplete in public datasets, consult multiple sources (e.g., official prescribing information, SmPCs, clinical trial records, researchandmarkets.com reports) to extract missing values

- Do not include any paragraphs, bullet points, summaries, or non-table content
- Each table must have a bold markdown header (e.g., **1. Current & Potential Formulations**) followed by the table

- Each table should be rich in detail. Include **multiple data points per field** wherever available:
    - List multiple formulations (3–5 if applicable)
    - Show multiple API and drug product manufacturers
    - Include at least 2–3 clinical trials with distinct trial IDs
    - List side effects in common, uncommon, and rare categories
    - Provide detailed dosage breakdowns by population (adult, pediatric, elderly)
    - Mention multiple known drug interactions (including with food and alcohol)

- Follow this exact structure and column order. **For Table 1, "Current & Potential Formulations", each row should describe a single type of formulation. The `Current Formulation` column and `Investigational Formulation` column are mutually exclusive for any given row. Populate only one of these two columns per row. If the formulation is currently available, fill the `Current Formulation` column. If it is in development, fill the `Investigational Formulation` column.**
**REMEMBER: NO N/A VALUES ALLOWED - FILL EVERY FIELD WITH ACTUAL DATA**
**1. Current & Potential Formulations**

| Current Formulation | Investigational Formulation | Bioavailability & Dosage | PK Challenges | Opportunity | Half-life | Molecular Weight | Market Size Estimate (2030) |
|---|---|---|---|---|---|---|---|

**2. Manufacturers, Roles & Regulatory Status**

| Manufacturer | Role | Formulations | Regulatory Status | Price |

**3. Investigational Formulations & Clinical Development**

| Formulation Type | Development Stage | Developer / Institution | Clinical Trial Status | Key PK Considerations | Opportunities |

**4. Global Market Overview (2025–2034)**

| Region | 2025 Revenue Estimate | 2030–2034 Projection | CAGR (2025–2034) | Key Drivers |
|---|---|---|---|---|
| Global | | | | |
| United States | | | | |
| Europe | | | | |
| Asia-Pacific | | | | |

**5. Formulations & Market Potential**

| Formulation | Current Status | Market Potential | Notes |

**6. Extra Info**

    | Company details | Product details | Molecular Weight (MW) | Melting Point | Bioavailability | Log P values | Half-life | Dosage form and presentation (with quantity, frequency, and total daily dose) | Cmax and Tmax | Clinical trial information (from clinicaltrials.gov) | Branded or generic competitors | Patents and expiration dates | Market analysis (company filings, online data) | Recent publications (new uses of the molecule) |



    **MANDATORY RULES - FOLLOW EXACTLY:**
        1. **NEVER write N/A, "Not available", "Unknown", or leave fields empty**
        2. **Every field must contain actual data**
        3. **If you can't find specific data, use data from similar drugs**
        4. **If no similar drugs, provide reasonable estimates**
        5. **Always search multiple sources before giving up**
        - If initial sources don't have specific data, search deeper using:
          * Company investor relations pages and annual reports
          * Patent databases (USPTO, EPO, WIPO)
          * Clinical trial registries (ClinicalTrials.gov, EU Clinical Trials Register)
          * Drug compendiums (Martindale, AHFS Drug Information)
          * Regulatory submission documents (FDA Drug Approval Packages, EMA Assessment Reports)
          * Scientific literature databases (PubMed, Scopus, Web of Science)
          * Market research databases (Evaluate Pharma, IQVIA, researchandmarkets.com)
          * Drug pricing databases (GoodRx, SingleCare, RxSaver)
        
        **Data Extraction Strategy:**
        - For molecular properties: Search chemical databases (PubChem, ChemSpider, DrugBank)
        - For clinical trials: Search ClinicalTrials.gov with multiple search terms
        - For market data: Check company financial reports, investor presentations
        - For formulations: Search FDA Orange Book, EMA product information
        - For patents: Search patent databases with drug name and chemical structure
        - For competitors: Search drug compendiums and market analysis reports
        
        **Fallback Data Sources:**
        - If specific data unavailable, provide related/approximate data with clear indication
        - Use data from similar drugs in same class as reference
        - Include historical data if current data unavailable
        - Search international databases (Health Canada, TGA Australia, PMDA Japan)
- Fill in each table with real, up-to-date data from authoritative medical sources; do not write generic phrases like "No data available" or cite non-authoritative sources. Instead, search reputable databases (e.g., FDA, EMA, PubMed, ClinicalTrials.gov, company websites) to find accurate information for every field. If a value is not publicly available but is on a paid/subscription service like researchandmarkets.com or PharmaCircle, note that fact.

- Do not repeat the same content across tables
- Always include sources at the bottom of each table (e.g., [FDA.gov, 2025])
- Do not use generic phrases like "No data available" or cite non-authoritative sources. Use tr
        """

        return base_prompt
    except Exception as e:
        if logger:
            logger.error(f"Error creating drug search prompt: {e}")
        raise HTTPException(status_code=500, detail=f"Failed to create search prompt: {str(e)}")

def create_market_analysis_prompt(drug_name: str) -> str:
    """Create a market analysis prompt for drug market research"""
    try:
        market_prompt = f"""
        You are a pharmaceutical market analyst and industry expert. Conduct a comprehensive market analysis for the drug "{drug_name}" and provide detailed market intelligence from authoritative sources.

        **MARKET ANALYSIS OBJECTIVE:**
        Provide a thorough market analysis covering market size, competitive landscape, regulatory status, commercial opportunities, and market challenges for {drug_name}.

        **SEARCH REQUIREMENTS:**
        Search for comprehensive market data from authoritative pharmaceutical and market research sources including:
        - Company financial reports and investor presentations
        - Market research databases (Evaluate Pharma, IQVIA, researchandmarkets.com)
        - Regulatory databases (FDA, EMA, Health Canada)
        - Patent databases (USPTO, EPO, WIPO)
        - Clinical trial registries (ClinicalTrials.gov, EU Clinical Trials Register)
        - Pharmaceutical industry reports and publications
        - Company annual reports and SEC filings
        - Market intelligence platforms (PharmaCircle, Cortellis, AdisInsight)
        - Drug pricing databases (GoodRx, SingleCare, RxSaver)
        - Medical literature databases (PubMed, Scopus, Web of Science)

        **OUTPUT FORMAT:**
        Provide the analysis in exactly **five markdown tables** with the following structure:

        **1. Market Size & Growth Analysis**

        | Market Segment | Current Market Size (2024) | Projected Market Size (2030) | CAGR (2024-2030) | Growth Drivers | Market Restraints |
        |---|---|---|---|---|---|
        | Global Market | | | | | |
        | North America | | | | | |
        | Europe | | | | | |
        | Asia-Pacific | | | | | |
        | Rest of World | | | | | |

        **2. Competitive Landscape**

        | Company/Manufacturer | Market Share (%) | Brand Names | Key Strengths | Competitive Position | Recent Developments |
        |---|---|---|---|---|---|
        | | | | | | |

        **3. Regulatory & Patent Status**

        | Regulatory Aspect | Status | Expiration Date | Impact on Market | Geographic Coverage |
        |---|---|---|---|---|
        | FDA Approval | | | | |
        | EMA Approval | | | | |
        | Patent Protection | | | | |
        | Regulatory Exclusivity | | | | |
        | Generic Entry Timeline | | | | |

        **4. Commercial Opportunities & Market Gaps**

        | Opportunity Area | Market Potential | Unmet Needs | Entry Barriers | Strategic Recommendations |
        |---|---|---|---|---|
        | Geographic Expansion | | | | |
        | New Indications | | | | |
        | Formulation Improvements | | | | |
        | Pricing Strategies | | | | |
        | Partnership Opportunities | | | | |

        **5. Market Challenges & Risk Analysis**

        | Challenge Category | Risk Level | Impact on Market | Mitigation Strategies | Timeline |
        |---|---|---|---|---|
        | Regulatory Risks | | | | |
        | Competitive Threats | | | | |
        | Pricing Pressures | | | | |
        | Reimbursement Issues | | | | |
        | Supply Chain Risks | | | | |

        **MANDATORY REQUIREMENTS:**
        1. **NO EMPTY FIELDS**: Every cell must contain actual data or reasonable estimates
        2. **CURRENT DATA**: Focus on 2023-2025 data with projections to 2030
        3. **AUTHORITATIVE SOURCES**: Use only credible pharmaceutical and market research sources
        4. **COMPREHENSIVE COVERAGE**: Include global, regional, and local market perspectives
        5. **QUANTITATIVE DATA**: Provide specific numbers, percentages, and financial figures
        6. **SOURCE CITATIONS**: Include source citations at the bottom of each table
        7. **STRATEGIC INSIGHTS**: Provide actionable market intelligence and recommendations

        **DATA VALIDATION:**
        - Cross-reference information from multiple sources
        - Verify financial data from company reports
        - Confirm regulatory status from official databases
        - Validate market projections with industry reports
        - Check patent information from official patent offices

        **SEARCH STRATEGY:**
        - Search for "{drug_name} market analysis", "{drug_name} pharmaceutical market", "{drug_name} sales revenue"
        - Look for "{drug_name} competitive landscape", "{drug_name} market share"
        - Find "{drug_name} regulatory status", "{drug_name} patent expiration"
        - Research "{drug_name} market opportunities", "{drug_name} unmet needs"
        - Check "{drug_name} pricing strategy", "{drug_name} reimbursement"

        **FALLBACK APPROACH:**
        - If specific data unavailable, use data from similar drugs in the same therapeutic class
        - Provide market estimates based on comparable products
        - Include historical data trends if current data limited
        - Use industry benchmarks and market intelligence reports

        Remember: This is a professional market analysis that will be used for strategic decision-making. Ensure all data is accurate, current, and properly sourced.
        """

        return market_prompt
    except Exception as e:
        if logger:
            logger.error(f"Error creating market analysis prompt: {e}")
        raise HTTPException(status_code=500, detail=f"Failed to create market analysis prompt: {str(e)}")

def create_formulation_analysis_prompt(drug_name: str) -> str:
    """Create a formulation analysis prompt for drug formulation research"""
    try:
        formulation_prompt = f"""
        You are a pharmaceutical formulation expert and drug delivery specialist. Conduct a comprehensive formulation analysis for the drug "{drug_name}" and provide detailed formulation intelligence from authoritative sources.

        **FORMULATION ANALYSIS OBJECTIVE:**
        Provide a thorough formulation analysis covering current formulations, physicochemical properties, delivery challenges, formulation opportunities, and development considerations for {drug_name}.

        **SEARCH REQUIREMENTS:**
        Search for comprehensive formulation data from authoritative pharmaceutical and scientific sources including:
        - FDA drug approval packages and labeling information
        - EMA product information and assessment reports
        - Scientific literature databases (PubMed, Scopus, Web of Science)
        - Pharmaceutical compendiums (Martindale, AHFS Drug Information)
        - Patent databases (USPTO, EPO, WIPO) for formulation patents
        - Clinical trial registries (ClinicalTrials.gov, EU Clinical Trials Register)
        - Pharmaceutical company technical documents and product monographs
        - Drug delivery and formulation research journals
        - Regulatory submission documents and technical files
        - Chemical and pharmaceutical databases (PubChem, DrugBank, ChemSpider)

        **OUTPUT FORMAT:**
        Provide the analysis in exactly **six markdown tables** with the following structure:

        **1. Current Formulations & Specifications**

        | Formulation Type | Dosage Form | Strength/Concentration | Administration Route | Dosing Frequency | Excipients | Manufacturer |
        |---|---|---|---|---|---|---|
        | | | | | | | |

        **2. Physicochemical Properties**

        | Property | Value | Unit | Significance | Stability Considerations |
        |---|---|---|---|---|
        | Molecular Weight | | Da | | |
        | Chemical Structure | | | | |
        | Solubility | | | | |
        | BCS Classification | | | | |
        | pH Sensitivity | | | | |
        | Temperature Stability | | | | |

        **3. Delivery Challenges & Limitations**

        | Challenge Category | Specific Issue | Impact on Formulation | Current Mitigation Strategies |
        |---|---|---|---|
        | Bioavailability | | | |
        | Stability | | | |
        | Patient Compliance | | | |
        | Administration | | | |
        | Manufacturing | | | |

        **4. Formulation Opportunities & Innovations**

        | Opportunity Area | Technology/Approach | Potential Benefits | Development Status |
        |---|---|---|---|
        | Alternative Routes | | | |
        | Novel Delivery Systems | | | |
        | Sustained Release | | | |
        | Combination Products | | | |
        | Patient-Friendly Devices | | | |

        **5. Development Considerations**

        | Consideration | Requirements | Challenges | Solutions |
        |---|---|---|---|
        | Regulatory Compliance | | | |
        | Manufacturing Scalability | | | |
        | Cost-Effectiveness | | | |
        | Intellectual Property | | | |
        | Quality Control | | | |

        **6. Technical Specifications & Quality Parameters**

        | Parameter | Specification | Test Method | Acceptance Criteria |
        |---|---|---|---|
        | Potency | | | |
        | Purity | | | |
        | Sterility | | | |
        | Stability | | | |
        | Bioavailability | | | |

        **MANDATORY REQUIREMENTS:**
        1. **NO EMPTY FIELDS**: Every cell must contain actual data or reasonable estimates
        2. **TECHNICAL ACCURACY**: Use precise pharmaceutical and formulation terminology
        3. **AUTHORITATIVE SOURCES**: Use only credible pharmaceutical and scientific sources
        4. **COMPREHENSIVE COVERAGE**: Include all major formulation aspects and considerations
        5. **QUANTITATIVE DATA**: Provide specific values, concentrations, and technical specifications
        6. **SOURCE CITATIONS**: Include source citations at the bottom of each table
        7. **FORMULATION EXPERTISE**: Demonstrate deep understanding of pharmaceutical formulation principles

        **DATA VALIDATION:**
        - Cross-reference information from multiple sources
        - Verify formulation data from official drug labels and monographs
        - Confirm physicochemical properties from chemical databases
        - Validate delivery challenges with clinical and scientific literature
        - Check patent information for formulation innovations
        - Verify regulatory requirements from official databases

        **SEARCH STRATEGY:**
        - Search for "{drug_name} formulation", "{drug_name} dosage forms", "{drug_name} drug delivery"
        - Look for "{drug_name} physicochemical properties", "{drug_name} BCS classification"
        - Find "{drug_name} bioavailability", "{drug_name} stability profile"
        - Research "{drug_name} novel formulations", "{drug_name} sustained release"
        - Check "{drug_name} FDA labeling", "{drug_name} EMA product information"
        - Search "{drug_name} patent formulations", "{drug_name} drug delivery systems"

        **FALLBACK APPROACH:**
        - If specific data unavailable, use data from similar drugs in the same therapeutic class
        - Provide formulation estimates based on comparable products
        - Include general formulation principles and best practices
        - Use industry standards and regulatory guidelines

        Remember: This is a professional formulation analysis that will be used for pharmaceutical development and regulatory submissions. Ensure all data is accurate, current, and properly sourced from authoritative pharmaceutical and scientific sources.
        """

        return formulation_prompt
    except Exception as e:
        if logger:
            logger.error(f"Error creating formulation analysis prompt: {e}")
        raise HTTPException(status_code=500, detail=f"Failed to create formulation analysis prompt: {str(e)}")

def create_pharmacokinetic_analysis_prompt(drug_name: str) -> str:
    """
    Create a comprehensive pharmacokinetic analysis prompt for a drug.
    
    Args:
        drug_name: Name of the drug to analyze
        
    Returns:
        Detailed prompt for pharmacokinetic analysis
    """
    try:
        prompt = f"""You are a pharmaceutical pharmacokinetic expert with extensive knowledge of drug absorption, distribution, metabolism, and elimination (ADME) properties. Your task is to provide a comprehensive pharmacokinetic analysis for {drug_name}.

## MANDATORY REQUIREMENTS:

1. **Act as a Pharmacokinetic Expert**: Provide authoritative, evidence-based pharmacokinetic information
2. **Comprehensive ADME Analysis**: Cover all aspects of absorption, distribution, metabolism, and elimination
3. **Structured Format**: Present information in exactly 7 organized sections with clear subsections
4. **Quantitative Data**: Include specific values, ranges, and measurements where available
5. **Source Citations**: Provide authoritative source citations for all data
6. **Clinical Relevance**: Connect pharmacokinetic properties to clinical implications
7. **Current Data**: Ensure all information is up-to-date and accurate

## REQUIRED OUTPUT STRUCTURE:

Generate a comprehensive pharmacokinetic analysis with exactly these 7 tables:

### 1. ABSORPTION ANALYSIS
| Parameter | Value | Route | Clinical Significance | Source |
|---|---|---|---|---|
| Bioavailability | [Value] | [Route] | [Significance] | [Source] |
| Absorption Rate | [Value] | [Route] | [Significance] | [Source] |
| Food Effects | [Value] | [Route] | [Significance] | [Source] |
| Factors Affecting | [Value] | [Route] | [Significance] | [Source] |

### 2. DISTRIBUTION ANALYSIS
| Parameter | Value | Unit | Clinical Significance | Source |
|---|---|---|---|---|
| Volume of Distribution | [Value] | [Unit] | [Significance] | [Source] |
| Protein Binding | [Value] | [Unit] | [Significance] | [Source] |
| Tissue Distribution | [Value] | [Unit] | [Significance] | [Source] |
| BBB Penetration | [Value] | [Unit] | [Significance] | [Source] |
| Placental Transfer | [Value] | [Unit] | [Significance] | [Source] |

### 3. METABOLISM ANALYSIS
| Parameter | Value | Enzyme/Pathway | Clinical Significance | Source |
|---|---|---|---|---|
| Primary Pathways | [Value] | [Enzyme] | [Significance] | [Source] |
| CYP Involvement | [Value] | [Enzyme] | [Significance] | [Source] |
| Active Metabolites | [Value] | [Enzyme] | [Significance] | [Source] |
| Genetic Polymorphisms | [Value] | [Enzyme] | [Significance] | [Source] |
| First-Pass Metabolism | [Value] | [Enzyme] | [Significance] | [Source] |

### 4. ELIMINATION ANALYSIS
| Parameter | Value | Unit | Clinical Significance | Source |
|---|---|---|---|---|
| Elimination Half-Life | [Value] | [Unit] | [Significance] | [Source] |
| Clearance Mechanisms | [Value] | [Unit] | [Significance] | [Source] |
| Dose Proportionality | [Value] | [Unit] | [Significance] | [Source] |
| Special Populations | [Value] | [Unit] | [Significance] | [Source] |

### 5. DRUG INTERACTIONS ANALYSIS
| Interaction Type | Potential | Severity | Clinical Impact | Source |
|---|---|---|---|---|
| CYP Inhibition | [Value] | [Severity] | [Impact] | [Source] |
| CYP Induction | [Value] | [Severity] | [Impact] | [Source] |
| Transporter Interactions | [Value] | [Severity] | [Impact] | [Source] |
| Clinical Interactions | [Value] | [Severity] | [Impact] | [Source] |
| Food Interactions | [Value] | [Severity] | [Impact] | [Source] |
| Herb Interactions | [Value] | [Severity] | [Impact] | [Source] |

### 6. PK/PD RELATIONSHIPS ANALYSIS
| Parameter | Value | Clinical Significance | Monitoring | Source |
|---|---|---|---|---|
| Concentration-Effect | [Value] | [Significance] | [Monitoring] | [Source] |
| Therapeutic Window | [Value] | [Significance] | [Monitoring] | [Source] |
| Dosing Rationale | [Value] | [Significance] | [Monitoring] | [Source] |
| Therapeutic Monitoring | [Value] | [Significance] | [Monitoring] | [Source] |

### 7. CLINICAL IMPLICATIONS ANALYSIS
| Parameter | Recommendation | Population | Monitoring | Source |
|---|---|---|---|---|
| Dosing Adjustments | [Value] | [Population] | [Monitoring] | [Source] |
| Loading Dose | [Value] | [Population] | [Monitoring] | [Source] |
| Steady-State | [Value] | [Population] | [Monitoring] | [Source] |
| Monitoring Parameters | [Value] | [Population] | [Monitoring] | [Source] |
| Safety Considerations | [Value] | [Population] | [Monitoring] | [Source] |

## DATA SOURCES TO CONSULT:

- **Regulatory Databases**: FDA drug approval packages, EMA product information, Health Canada databases
- **Scientific Literature**: PubMed, Scopus, Web of Science, pharmacokinetic research journals
- **Drug Information Resources**: DrugBank, PubChem, RxList, MedlinePlus
- **Clinical Trial Data**: ClinicalTrials.gov, EU Clinical Trials Register
- **Pharmacokinetic Databases**: PK/PD databases, drug interaction databases
- **Manufacturer Information**: Official product monographs and prescribing information
- **Peer-Reviewed Journals**: Clinical pharmacokinetics, drug metabolism, and pharmacology journals

## OUTPUT FORMAT:

Start with a brief introduction about the drug and its pharmacokinetic importance, then provide the 7 structured tables with detailed pharmacokinetic parameters. Each table must follow the exact format specified above with proper headers and data in each column. Include specific pharmacokinetic parameters, clinical implications, and source citations throughout. Ensure all tables are properly formatted with markdown table syntax.

## QUALITY REQUIREMENTS:

- **Accuracy**: All pharmacokinetic data must be accurate and current
- **Completeness**: Cover all major pharmacokinetic aspects comprehensively
- **Clinical Relevance**: Connect pharmacokinetic properties to clinical practice
- **Source Validation**: Use authoritative, peer-reviewed sources
- **Quantitative Precision**: Include specific values, ranges, and measurements
- **Professional Language**: Use appropriate pharmacokinetic terminology

Provide a comprehensive, well-structured pharmacokinetic analysis that would be suitable for pharmaceutical professionals, researchers, and healthcare providers."""
        
        return prompt
        
    except Exception as e:
        logger.error(f"Error creating pharmacokinetic analysis prompt: {e}")
        raise HTTPException(status_code=500, detail=f"Failed to create pharmacokinetic analysis prompt: {str(e)}")
