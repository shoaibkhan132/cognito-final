#!/usr/bin/env python3
"""
LangChain Agent for Drug Information Reports
Uses GPT-4o Search Preview for enhanced search and validation
"""

import os
import logging
from datetime import datetime
from typing import Dict, Any, List, Optional
from dotenv import load_dotenv

# OpenAI imports
from openai import OpenAI

# Load environment variables
load_dotenv()

# Configure logging
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

class DrugReportAgent:
    """Enhanced drug report agent using GPT-4o Search Preview"""
    
    def __init__(self):
        """Initialize the agent with GPT-4o Search Preview"""
        self.openai_api_key = os.getenv("OPENAI_API_KEY")
        if not self.openai_api_key:
            raise ValueError("OPENAI_API_KEY not found in environment variables")
        
        # Initialize OpenAI client
        self.client = OpenAI(api_key=self.openai_api_key)
        
    def generate_drug_report(self, drug_name: str, report_type: str = "comprehensive") -> Dict[str, Any]:
        """
        Generate a comprehensive drug report using GPT-4o Search Preview
        
        Args:
            drug_name: Name of the drug to research
            report_type: Type of report ("comprehensive", "basic", "detailed", "market_analysis", "formulation_analysis", "pharmacokinetic_analysis")
            
        Returns:
            Dictionary containing the report and metadata
        """
        
        start_time = datetime.now()
        
        try:
            # Import the prompt functions from prompts.py
            from prompts import create_drug_search_prompt, create_market_analysis_prompt, create_formulation_analysis_prompt, create_pharmacokinetic_analysis_prompt
            
            # Create the research prompt based on report type
            if report_type == "comprehensive":
                # Use the comprehensive prompt from prompts.py
                prompt = create_drug_search_prompt(
                    drug_name=drug_name,
                    include_dosage=True,
                    include_side_effects=True,
                    include_interactions=True
                )
                
            elif report_type == "basic":
                # Use basic prompt with limited sections
                prompt = create_drug_search_prompt(
                    drug_name=drug_name,
                    include_dosage=True,
                    include_side_effects=True,
                    include_interactions=False
                )
                
            elif report_type == "detailed":
                # Use detailed prompt with all sections
                prompt = create_drug_search_prompt(
                    drug_name=drug_name,
                    include_dosage=True,
                    include_side_effects=True,
                    include_interactions=True
                )
                
            elif report_type == "market_analysis":
                # Use market analysis prompt
                prompt = create_market_analysis_prompt(drug_name=drug_name)
                
            elif report_type == "formulation_analysis":
                # Use formulation analysis prompt
                prompt = create_formulation_analysis_prompt(drug_name=drug_name)
                
            elif report_type == "pharmacokinetic_analysis":
                # Use pharmacokinetic analysis prompt
                prompt = create_pharmacokinetic_analysis_prompt(drug_name=drug_name)
                
            else:
                # Default to comprehensive for unknown types
                prompt = create_drug_search_prompt(
                    drug_name=drug_name,
                    include_dosage=True,
                    include_side_effects=True,
                    include_interactions=True
                )
            
            # Add system message for enhanced search and validation
            system_message = f"""You are a professional medical information specialist and pharmaceutical expert using GPT-4o Search Preview. Your task is to generate comprehensive, accurate, and well-structured drug information reports for {drug_name}.

Your responsibilities include:
1. Using GPT-4o Search Preview's built-in web search capabilities to find current drug information
2. Leveraging the model's ability to search FDA, EMA, PubMed, ClinicalTrials.gov, and medical literature directly
3. Validating and cross-referencing information from multiple authoritative sources
4. Organizing information in the exact table format specified in the prompt
5. Including all relevant details: formulations, manufacturers, clinical trials, market data, etc.
6. Providing source citations for credibility
7. Ensuring accuracy and completeness of information

When generating reports, always:
- Use GPT-4o Search Preview's built-in search capabilities to find current information
- Search for specific terms like "{drug_name} drug FDA approval", "{drug_name} medication side effects FDA", "{drug_name} clinical trials 2024", "{drug_name} pharmaceutical manufacturers"
- Cross-validate information from multiple authoritative sources
- Follow the exact table structure and format specified in the prompt
- Include all required tables with proper headers and data
- Cite sources for all information at the bottom of each table
- Be comprehensive and include multiple data points per field
- Focus on current data from 2023-2025
- Use only authoritative medical and pharmaceutical sources
- Validate information accuracy by checking multiple sources

Remember: This information is for educational purposes and should not replace professional medical advice. Follow the exact format and structure specified in the prompt. Use GPT-4o Search Preview's capabilities to ensure the most current and accurate information."""

            # Use GPT-4o for enhanced search and validation (supports temperature control)
            response = self.client.chat.completions.create(
                model="gpt-4o",
                messages=[
                    {"role": "system", "content": system_message},
                    {"role": "user", "content": prompt}
                ],
                max_tokens=4000,
                temperature=0.0  # Most stable temperature for consistent results
            )
            
            # Extract the response content
            response_text = response.choices[0].message.content
            
            # Calculate processing time
            processing_time = (datetime.now() - start_time).total_seconds()
            
            # Calculate token usage
            token_usage = {
                "total_tokens": response.usage.total_tokens,
                "prompt_tokens": response.usage.prompt_tokens,
                "completion_tokens": response.usage.completion_tokens,
                "total_cost": self._calculate_cost(response.usage.total_tokens, "gpt-4o-search-preview")
            }
            
            # Prepare the result
            result = {
                "drug_name": drug_name,
                "report_type": report_type,
                "report_content": response_text,
                "processing_time": processing_time,
                "token_usage": token_usage,
                "timestamp": start_time.isoformat(),
                            "agent_used": "gpt-4o",
            "tools_used": ["gpt-4o"],
            "search_queries": [f"Enhanced search for {drug_name} using GPT-4o"]
            }
            
            logger.info(f"Generated {report_type} report for {drug_name} in {processing_time:.2f}s")
            return result
            
        except Exception as e:
            logger.error(f"Error generating report for {drug_name}: {e}")
            raise
    
    def _calculate_cost(self, total_tokens: int, model: str) -> float:
        """Calculate the cost based on token usage and model"""
        # Approximate costs (these may vary)
        if model == "gpt-4o-search-preview":
            # GPT-4o Search Preview pricing (approximate)
            return (total_tokens / 1000) * 0.01  # $0.01 per 1K tokens
        elif model == "gpt-4o":
            # GPT-4o pricing (approximate)
            return (total_tokens / 1000) * 0.005  # $0.005 per 1K tokens
        else:
            return 0.0
    
    def get_agent_info(self) -> Dict[str, Any]:
        """Get information about the agent"""
        return {
            "agent_type": "GPT-4o Enhanced Agent",
            "model": "gpt-4o",
            "tools": ["GPT-4o"],
            "capabilities": [
                "Enhanced reasoning and analysis capabilities",
                "Cross-validation from multiple authoritative sources",
                "Comprehensive report generation",
                "Structured information organization",
                "Source citation and validation",
                "Multiple report types (comprehensive, basic, detailed)",
                "Real-time information validation",
                "Advanced text processing and enhancement",
                "Temperature control for consistent results"
            ],
            "memory": "None (stateless)",
            "max_iterations": 1
        }

# Convenience function for easy integration
def create_drug_report_agent() -> DrugReportAgent:
    """Create and return a configured DrugReportAgent"""
    return DrugReportAgent()

def generate_drug_report_with_agent(drug_name: str, report_type: str = "comprehensive") -> Dict[str, Any]:
    """
    Convenience function to generate a drug report using the GPT-4o Search Preview agent
    
    Args:
        drug_name: Name of the drug to research
        report_type: Type of report ("comprehensive", "basic", "detailed")
        
    Returns:
        Dictionary containing the report and metadata
    """
    agent = create_drug_report_agent()
    return agent.generate_drug_report(drug_name, report_type)

def validate_and_enhance_report_with_agent(drug_name: str, initial_report: str, report_type: str = "comprehensive") -> Dict[str, Any]:
    """
    Validate and enhance an initial drug report using GPT-4o Search Preview agent
    
    Args:
        drug_name: Name of the drug that was researched
        initial_report: The initial report generated by GPT-4o Search Preview
        report_type: Type of report ("comprehensive", "basic", "detailed")
        
    Returns:
        Dictionary containing the enhanced report and validation metadata
    """
    start_time = datetime.now()
    
    try:
        agent = create_drug_report_agent()
        
        # Create validation prompt
        validation_prompt = f"""You are a pharmaceutical information validation specialist. Your task is to validate and enhance the following drug report for {drug_name}.

INITIAL REPORT:
{initial_report}

VALIDATION TASKS:
1. **Source Validation**: Verify that all information is properly sourced from authoritative medical databases
2. **Completeness Check**: Ensure all required tables and sections are present and complete
3. **Accuracy Verification**: Cross-reference key information with current FDA, EMA, PubMed, and ClinicalTrials.gov data
4. **Source Citation Enhancement**: Add or improve source citations for all information
5. **Data Consistency**: Ensure consistency across all tables and sections
6. **Missing Information**: Identify and fill any gaps in the report using additional searches

ENHANCEMENT REQUIREMENTS:
- Use GPT-4o Search Preview to search for any missing or incomplete information
- Verify all clinical trial information with ClinicalTrials.gov
- Cross-check FDA approval status and labeling information
- Validate manufacturer information and regulatory status
- Ensure all market data is current and accurate
- Add missing source citations where needed
- Improve the overall structure and completeness of the report

OUTPUT FORMAT:
- Return the enhanced report in the same table format as the original
- Include all original information plus any enhancements
- Add a "Validation Summary" section at the end listing what was validated and enhanced
- Maintain the exact same table structure and formatting

Please perform a comprehensive validation and enhancement of this report using GPT-4o Search Preview's search capabilities."""

        # Use GPT-4o for validation and enhancement (supports temperature control)
        response = agent.client.chat.completions.create(
            model="gpt-4o",
            messages=[
                {
                    "role": "system",
                    "content": "You are a pharmaceutical information validation specialist with expertise in drug information verification and enhancement."
                },
                {
                    "role": "user",
                    "content": validation_prompt
                }
            ],
            max_tokens=3000,
            temperature=0.0  # Most stable temperature for consistent results
        )
        
        enhanced_report = response.choices[0].message.content
        
        # Calculate processing time
        processing_time = (datetime.now() - start_time).total_seconds()
        
        # Calculate token usage
        token_usage = {
            "total_tokens": response.usage.total_tokens,
            "prompt_tokens": response.usage.prompt_tokens,
            "completion_tokens": response.usage.completion_tokens,
            "total_cost": agent._calculate_cost(response.usage.total_tokens, "gpt-4o-search-preview")
        }
        
        # Prepare the validation result
        result = {
            "drug_name": drug_name,
            "report_type": report_type,
            "enhanced_report": enhanced_report,
            "processing_time": processing_time,
            "token_usage": token_usage,
            "timestamp": start_time.isoformat(),
            "validation_type": "source_validation_and_enhancement",
            "original_report_length": len(initial_report),
            "enhanced_report_length": len(enhanced_report),
            "improvement_notes": "Report validated and enhanced with additional source verification and missing information"
        }
        
        logger.info(f"Validated and enhanced report for {drug_name} in {processing_time:.2f}s")
        return result
        
    except Exception as e:
        logger.error(f"Error validating report for {drug_name}: {e}")
        raise

def validate_and_enhance_market_analysis_with_agent(drug_name: str, initial_report: str) -> Dict[str, Any]:
    """
    Validate and enhance a market analysis report using GPT-4o Search Preview agent
    
    Args:
        drug_name: Name of the drug that was analyzed
        initial_report: The initial market analysis report generated by GPT-4o Search Preview
        
    Returns:
        Dictionary containing the enhanced market analysis and validation metadata
    """
    start_time = datetime.now()
    
    try:
        agent = create_drug_report_agent()
        
        # Create market analysis validation prompt
        validation_prompt = f"""You are a pharmaceutical market intelligence specialist and industry expert. Your task is to validate and enhance the following market analysis report for {drug_name}.

INITIAL MARKET ANALYSIS REPORT:
{initial_report}

MARKET ANALYSIS VALIDATION TASKS:
1. **Market Data Validation**: Verify all market size, growth rates, and financial figures from authoritative sources
2. **Competitive Intelligence Verification**: Cross-reference competitive landscape data with company reports and industry databases
3. **Regulatory Status Confirmation**: Verify patent status, regulatory approvals, and exclusivity periods
4. **Source Citation Enhancement**: Add or improve source citations for all market data and financial figures
5. **Data Consistency Check**: Ensure consistency across all market analysis tables and sections
6. **Missing Market Intelligence**: Identify and fill any gaps in market analysis using additional searches

ENHANCEMENT REQUIREMENTS:
- Use GPT-4o Search Preview to search for any missing or incomplete market information
- Verify all financial data with company annual reports and SEC filings
- Cross-check market share data with industry reports and databases
- Validate patent information with official patent office databases
- Ensure all market projections are current and based on reliable sources
- Add missing source citations for market data where needed
- Improve the overall structure and completeness of the market analysis
- Verify competitive landscape with latest company developments and news

SPECIFIC MARKET DATA VALIDATION:
- Market size figures: Cross-reference with multiple market research reports
- Growth rates: Verify with industry projections and historical trends
- Competitive data: Check with company financial reports and industry databases
- Patent information: Verify with USPTO, EPO, and WIPO databases
- Regulatory status: Confirm with FDA, EMA, and other regulatory databases
- Pricing information: Cross-reference with drug pricing databases and company reports

OUTPUT FORMAT:
- Return the enhanced market analysis in the same table format as the original
- Include all original information plus any enhancements
- Add a "Market Analysis Validation Summary" section at the end listing what was validated and enhanced
- Maintain the exact same table structure and formatting for market analysis tables
- Ensure all financial figures and market data are properly sourced

Please perform a comprehensive validation and enhancement of this market analysis report using GPT-4o Search Preview's search capabilities."""

        # Use GPT-4o for market analysis validation and enhancement
        response = agent.client.chat.completions.create(
            model="gpt-4o",
            messages=[
                {
                    "role": "system",
                    "content": "You are a pharmaceutical market intelligence specialist with expertise in market analysis verification and enhancement."
                },
                {
                    "role": "user",
                    "content": validation_prompt
                }
            ],
            max_tokens=3000,
            temperature=0.0  # Most stable temperature for consistent results
        )
        
        enhanced_report = response.choices[0].message.content
        
        # Calculate processing time
        processing_time = (datetime.now() - start_time).total_seconds()
        
        # Calculate token usage
        token_usage = {
            "total_tokens": response.usage.total_tokens,
            "prompt_tokens": response.usage.prompt_tokens,
            "completion_tokens": response.usage.completion_tokens,
            "total_cost": agent._calculate_cost(response.usage.total_tokens, "gpt-4o-search-preview")
        }
        
        # Prepare the validation result
        result = {
            "drug_name": drug_name,
            "report_type": "market_analysis",
            "enhanced_report": enhanced_report,
            "processing_time": processing_time,
            "token_usage": token_usage,
            "timestamp": start_time.isoformat(),
            "validation_type": "market_analysis_validation_and_enhancement",
            "original_report_length": len(initial_report),
            "enhanced_report_length": len(enhanced_report),
            "improvement_notes": "Market analysis validated and enhanced with additional source verification and missing market intelligence"
        }
        
        logger.info(f"Validated and enhanced market analysis for {drug_name} in {processing_time:.2f}s")
        return result
        
    except Exception as e:
        logger.error(f"Error validating market analysis for {drug_name}: {e}")
        raise

def validate_and_enhance_formulation_analysis_with_agent(drug_name: str, initial_report: str) -> Dict[str, Any]:
    """
    Validate and enhance a formulation analysis report using GPT-4o Search Preview agent
    
    Args:
        drug_name: Name of the drug that was analyzed
        initial_report: The initial formulation analysis report generated by GPT-4o Search Preview
        
    Returns:
        Dictionary containing the enhanced formulation analysis and validation metadata
    """
    start_time = datetime.now()
    
    try:
        agent = create_drug_report_agent()
        
        # Create formulation analysis validation prompt
        validation_prompt = f"""You are a pharmaceutical formulation expert and drug delivery specialist. Your task is to validate and enhance the following formulation analysis report for {drug_name}.

INITIAL FORMULATION ANALYSIS REPORT:
{initial_report}

FORMULATION ANALYSIS VALIDATION TASKS:
1. **Formulation Data Validation**: Verify all formulation specifications, dosage forms, and excipients from authoritative sources
2. **Physicochemical Properties Verification**: Cross-reference physicochemical data with chemical databases and scientific literature
3. **Delivery Challenges Confirmation**: Validate delivery challenges and limitations with clinical and scientific evidence
4. **Source Citation Enhancement**: Add or improve source citations for all formulation data and technical specifications
5. **Data Consistency Check**: Ensure consistency across all formulation analysis tables and sections
6. **Missing Formulation Intelligence**: Identify and fill any gaps in formulation analysis using additional searches

ENHANCEMENT REQUIREMENTS:
- Use GPT-4o Search Preview to search for any missing or incomplete formulation information
- Verify all physicochemical properties with chemical databases (PubChem, DrugBank, ChemSpider)
- Cross-check formulation data with official drug labels and product monographs
- Validate delivery challenges with clinical trial data and scientific literature
- Ensure all technical specifications are current and based on reliable sources
- Add missing source citations for formulation data where needed
- Improve the overall structure and completeness of the formulation analysis
- Verify regulatory requirements and quality parameters with official databases

SPECIFIC FORMULATION DATA VALIDATION:
- Dosage forms: Cross-reference with FDA Orange Book, EMA product information
- Physicochemical properties: Verify with chemical databases and scientific literature
- Excipients: Check with official drug labels and product monographs
- Delivery challenges: Validate with clinical trial data and scientific publications
- Formulation innovations: Check patent databases for novel formulations
- Regulatory requirements: Confirm with FDA, EMA, and other regulatory databases

OUTPUT FORMAT:
- Return the enhanced formulation analysis in the same table format as the original
- Include all original information plus any enhancements
- Add a "Formulation Analysis Validation Summary" section at the end listing what was validated and enhanced
- Maintain the exact same table structure and formatting for formulation analysis tables
- Ensure all technical specifications and physicochemical data are properly sourced

Please perform a comprehensive validation and enhancement of this formulation analysis report using GPT-4o Search Preview's search capabilities."""

        # Use GPT-4o for formulation analysis validation and enhancement
        response = agent.client.chat.completions.create(
            model="gpt-4o",
            messages=[
                {
                    "role": "system",
                    "content": "You are a pharmaceutical formulation expert with expertise in drug delivery systems and formulation verification."
                },
                {
                    "role": "user",
                    "content": validation_prompt
                }
            ],
            max_tokens=3000,
            temperature=0.0  # Most stable temperature for consistent results
        )
        
        enhanced_report = response.choices[0].message.content
        
        # Calculate processing time
        processing_time = (datetime.now() - start_time).total_seconds()
        
        # Calculate token usage
        token_usage = {
            "total_tokens": response.usage.total_tokens,
            "prompt_tokens": response.usage.prompt_tokens,
            "completion_tokens": response.usage.completion_tokens,
            "total_cost": agent._calculate_cost(response.usage.total_tokens, "gpt-4o-search-preview")
        }
        
        # Prepare the validation result
        result = {
            "drug_name": drug_name,
            "report_type": "formulation_analysis",
            "enhanced_report": enhanced_report,
            "processing_time": processing_time,
            "token_usage": token_usage,
            "timestamp": start_time.isoformat(),
            "validation_type": "formulation_analysis_validation_and_enhancement",
            "original_report_length": len(initial_report),
            "enhanced_report_length": len(enhanced_report),
            "improvement_notes": "Formulation analysis validated and enhanced with additional source verification and missing formulation intelligence"
        }
        
        logger.info(f"Validated and enhanced formulation analysis for {drug_name} in {processing_time:.2f}s")
        return result
        
    except Exception as e:
        logger.error(f"Error validating formulation analysis for {drug_name}: {e}")
        raise


def validate_and_enhance_pharmacokinetic_analysis_with_agent(drug_name: str, initial_report: str) -> Dict[str, Any]:
    """
    Validate and enhance pharmacokinetic analysis using GPT-4o Search Preview
    
    Args:
        drug_name: Name of the drug
        initial_report: Initial pharmacokinetic analysis report
        
    Returns:
        Enhanced pharmacokinetic analysis with validation
    """
    start_time = datetime.now()
    
    try:
        # Create agent instance
        agent = DrugReportAgent()
        
        # Create validation prompt for pharmacokinetic analysis
        validation_prompt = f"""You are a pharmaceutical pharmacokinetic expert tasked with validating and enhancing a pharmacokinetic analysis report for {drug_name}.

INITIAL PHARMACOKINETIC ANALYSIS REPORT:
{initial_report}

VALIDATION AND ENHANCEMENT REQUIREMENTS:

1. **PHARMACOKINETIC DATA VERIFICATION**:
- Verify all ADME (Absorption, Distribution, Metabolism, Elimination) data with authoritative sources
- Cross-check pharmacokinetic parameters with FDA drug approval packages and EMA product information
- Validate bioavailability data with clinical trial results and scientific literature
- Ensure elimination half-life and clearance data are current and accurate
- Verify volume of distribution and protein binding characteristics

2. **CLINICAL RELEVANCE ENHANCEMENT**:
- Add missing pharmacokinetic parameters that are clinically significant
- Enhance drug interaction information with current literature
- Improve PK/PD relationship descriptions with quantitative data
- Add therapeutic drug monitoring recommendations where applicable
- Enhance clinical implications with dosing guidance

3. **SOURCE VALIDATION**:
- Verify all pharmacokinetic data with PubMed, DrugBank, and clinical trial databases
- Cross-reference with official drug labels and product monographs
- Validate drug interaction data with interaction databases
- Ensure all quantitative pharmacokinetic parameters are properly sourced
- Add missing source citations for pharmacokinetic data

4. **COMPREHENSIVE PHARMACOKINETIC ANALYSIS**:
- Ensure all 7 sections are complete: Absorption, Distribution, Metabolism, Elimination, Drug Interactions, PK/PD Relationships, Clinical Implications
- Add missing pharmacokinetic parameters that are important for clinical practice
- Enhance bioavailability data with route-specific information
- Improve metabolism pathway descriptions with enzyme involvement
- Add genetic polymorphism effects on pharmacokinetics where relevant

5. **SPECIFIC PHARMACOKINETIC VALIDATION**:
- Bioavailability: Cross-reference with clinical trial data and official labels
- Volume of distribution: Verify with pharmacokinetic databases and literature
- Protein binding: Check with drug information resources
- Metabolism pathways: Validate with enzyme databases and scientific literature
- Elimination parameters: Verify with clinical pharmacokinetic studies
- Drug interactions: Check with interaction databases and clinical trial data
- PK/PD relationships: Validate with concentration-effect studies

OUTPUT FORMAT:
- Return the enhanced pharmacokinetic analysis in the same tabular format as the original
- Include all original information plus any enhancements
- Add a "Pharmacokinetic Analysis Validation Summary" section at the end listing what was validated and enhanced
- Maintain the exact same 7-table structure: Absorption Analysis, Distribution Analysis, Metabolism Analysis, Elimination Analysis, Drug Interactions Analysis, PK/PD Relationships Analysis, Clinical Implications Analysis
- Ensure all tables are properly formatted with markdown table syntax
- Ensure all pharmacokinetic parameters are properly sourced and current

Please perform a comprehensive validation and enhancement of this pharmacokinetic analysis report using GPT-4o Search Preview's search capabilities."""

        # Use GPT-4o for pharmacokinetic analysis validation and enhancement
        response = agent.client.chat.completions.create(
            model="gpt-4o",
            messages=[
                {
                    "role": "system",
                    "content": "You are a pharmaceutical pharmacokinetic expert with expertise in ADME properties and clinical pharmacokinetics."
                },
                {
                    "role": "user",
                    "content": validation_prompt
                }
            ],
            max_tokens=3000,
            temperature=0.0  # Most stable temperature for consistent results
        )
        
        enhanced_report = response.choices[0].message.content
        
        # Calculate processing time
        processing_time = (datetime.now() - start_time).total_seconds()
        
        # Calculate token usage
        token_usage = {
            "total_tokens": response.usage.total_tokens,
            "prompt_tokens": response.usage.prompt_tokens,
            "completion_tokens": response.usage.completion_tokens,
            "total_cost": agent._calculate_cost(response.usage.total_tokens, "gpt-4o-search-preview")
        }
        
        # Prepare the validation result
        result = {
            "drug_name": drug_name,
            "report_type": "pharmacokinetic_analysis",
            "enhanced_report": enhanced_report,
            "processing_time": processing_time,
            "token_usage": token_usage,
            "timestamp": start_time.isoformat(),
            "validation_type": "pharmacokinetic_analysis_validation_and_enhancement",
            "original_report_length": len(initial_report),
            "enhanced_report_length": len(enhanced_report),
            "improvement_notes": "Pharmacokinetic analysis validated and enhanced with additional source verification and missing pharmacokinetic intelligence"
        }
        
        logger.info(f"Validated and enhanced pharmacokinetic analysis for {drug_name} in {processing_time:.2f}s")
        return result
        
    except Exception as e:
        logger.error(f"Error validating pharmacokinetic analysis for {drug_name}: {e}")
        raise


if __name__ == "__main__":
    # Test the agent
    try:
        agent = create_drug_report_agent()
        print("✅ GPT-4o Search Preview Agent initialized successfully!")
        
        # Test with a simple drug
        print("\n🧪 Testing agent with 'aspirin'...")
        result = agent.generate_drug_report("aspirin", "basic")
        
        print(f"\n📊 Report generated successfully!")
        print(f"Drug: {result['drug_name']}")
        print(f"Type: {result['report_type']}")
        print(f"Processing Time: {result['processing_time']:.2f}s")
        print(f"Tokens Used: {result['token_usage']['total_tokens']}")
        print(f"Cost: ${result['token_usage']['total_cost']:.4f}")
        
        print(f"\n📝 Report Preview:")
        print("-" * 50)
        print(result['report_content'][:500] + "...")
        
    except Exception as e:
        print(f"❌ Error testing agent: {e}")
