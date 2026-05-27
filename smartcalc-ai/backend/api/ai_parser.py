import re
import os
import logging
from openai import OpenAI

logger = logging.getLogger(__name__)

# Initialize OpenAI client if token exists
OPENAI_API_KEY = os.getenv("OPENAI_API_KEY")
openai_client = OpenAI(api_key=OPENAI_API_KEY) if OPENAI_API_KEY else None

def local_rule_parser(query: str) -> dict:
    """
    Deterministic rule-based NLP math parser for common queries.
    Handles percentages, splits, loan EMIs, and simple unit conversions.
    """
    query_lower = query.lower().strip()
    
    # 1. Percentage calculations: "What is 25% of 4500?"
    pct_match = re.search(r'(?:what is\s+)?([\d\.]+)\s*%\s+of\s+([\d\.]+)', query_lower)
    if pct_match:
        percent = float(pct_match.group(1))
        amount = float(pct_match.group(2))
        expr = f"({percent} / 100) * {amount}"
        result = (percent / 100.0) * amount
        return {
            "success": True,
            "expression": expr,
            "result": str(result),
            "mode": "percentage",
            "explanation": f"Calculated {percent}% of {amount}."
        }
        
    # 2. Bill Split with tax: "split 5000 among 4 people with 18% tax"
    split_tax_match = re.search(r'split\s+([\d\.]+)\s+(?:among|between)\s+(\d+)\s+people\s+with\s+([\d\.]+)\s*%\s*tax', query_lower)
    if split_tax_match:
        amount = float(split_tax_match.group(1))
        people = int(split_tax_match.group(2))
        tax = float(split_tax_match.group(3))
        expr = f"({amount} * (1 + {tax}/100)) / {people}"
        result = (amount * (1 + tax/100.0)) / people
        return {
            "success": True,
            "expression": expr,
            "result": f"{result:.2f}",
            "mode": "financial",
            "explanation": f"Split {amount} among {people} people with {tax}% tax."
        }

    # 3. Simple Bill Split: "split 5000 among 4 people"
    split_match = re.search(r'split\s+([\d\.]+)\s+(?:among|between)\s+(\d+)', query_lower)
    if split_match:
        amount = float(split_match.group(1))
        people = int(split_match.group(2))
        expr = f"{amount} / {people}"
        result = amount / people
        return {
            "success": True,
            "expression": expr,
            "result": f"{result:.2f}",
            "mode": "financial",
            "explanation": f"Split {amount} among {people} people."
        }

    # 4. Loan EMI shorthand: "loan of 100000 at 8% for 5 years"
    loan_match = re.search(r'loan\s+(?:of\s+)?([\d\.]+)\s+at\s+([\d\.]+)\s*(?:%)\s+for\s+(\d+)\s*year', query_lower)
    if loan_match:
        principal = float(loan_match.group(1))
        annual_rate = float(loan_match.group(2))
        years = int(loan_match.group(3))
        
        # EMI calculation: P * r * (1+r)^n / ((1+r)^n - 1)
        r = (annual_rate / 12.0) / 100.0
        n = years * 12
        emi = (principal * r * ((1 + r) ** n)) / (((1 + r) ** n) - 1)
        
        return {
            "success": True,
            "expression": f"EMI for P={principal}, R={annual_rate}%, N={n} months",
            "result": f"{emi:.2f}",
            "mode": "financial",
            "explanation": f"Calculated Loan Monthly EMI for {years} years at {annual_rate}%."
        }

    # 5. Simple conversions: "100 fahrenheit to celsius"
    temp_match = re.search(r'([\d\.]+)\s*(fahrenheit|celsius|f|c)\s+to\s+(fahrenheit|celsius|f|c)', query_lower)
    if temp_match:
        val = float(temp_match.group(1))
        from_unit = temp_match.group(2)
        to_unit = temp_match.group(3)
        
        if from_unit in ('fahrenheit', 'f') and to_unit in ('celsius', 'c'):
            res = (val - 32) * 5/9
            return {
                "success": True,
                "expression": f"({val} - 32) * 5/9",
                "result": f"{res:.2f}",
                "mode": "converter",
                "explanation": f"Converted {val}°F to {res:.2f}°C."
            }
        elif from_unit in ('celsius', 'c') and to_unit in ('fahrenheit', 'f'):
            res = (val * 9/5) + 32
            return {
                "success": True,
                "expression": f"({val} * 9/5) + 32",
                "result": f"{res:.2f}",
                "mode": "converter",
                "explanation": f"Converted {val}°C to {res:.2f}°F."
            }

    return {"success": False, "error": "Query did not match local calculation rules."}

def ai_parse_calculation(query: str) -> dict:
    """
    Parses a natural language calculation query into a clean math expression.
    Uses OpenAI if available, otherwise falls back to local rules.
    """
    # 1. Try local rules first to avoid API costs
    local_result = local_rule_parser(query)
    if local_result["success"]:
        return local_result

    # 2. If OpenAI client is initialized, use GPT model
    if openai_client:
        try:
            system_prompt = (
                "You are an expert mathematical parsing agent. Your task is to take a natural language math question "
                "and translate it into: \n"
                "1. A clean, evaluable mathematical expression (e.g. '0.25 * 4500' or '5000 / 4').\n"
                "2. A brief plain-text explanation of the operation.\n"
                "3. A calculator mode ('basic', 'scientific', 'financial', 'converter', 'percentage').\n"
                "Respond ONLY in a valid JSON object with the following keys:\n"
                "{\n"
                "  \"expression\": \"string math expression\",\n"
                "  \"explanation\": \"brief explanation\",\n"
                "  \"mode\": \"mode_type\"\n"
                "}\n"
                "Do not include any Markdown tags or extra text."
            )

            response = openai_client.chat.completions.create(
                model="gpt-3.5-turbo",
                messages=[
                    {"role": "system", "content": system_prompt},
                    {"role": "user", "content": query}
                ],
                max_tokens=150,
                temperature=0.0
            )

            import json
            answer_str = response.choices[0].message.content.strip()
            # Clean possible markdown wrapping if any
            if answer_str.startswith("```"):
                answer_str = re.sub(r'^```json\s*|\s*```$', '', answer_str, flags=re.MULTILINE)
            
            parsed = json.loads(answer_str)
            
            # Simple math execution safety check for basic evaluation
            try:
                # Basic sanitation
                expr = parsed["expression"]
                if re.match(r'^[0-9+\-*/(). ]+$', expr):
                    result = str(eval(expr))
                else:
                    result = "Parsed successfully (requires advanced evaluation)"
            except Exception:
                result = "N/A"
                
            return {
                "success": True,
                "expression": parsed["expression"],
                "result": result,
                "mode": parsed.get("mode", "basic"),
                "explanation": parsed["explanation"]
            }

        except Exception as e:
            logger.error(f"OpenAI parsing failed: {e}")
            # Fall back to error response

    return {
        "success": False,
        "error": "Unable to parse this sentence. Try typing it in standard numbers like '25 * 50' or '25% of 5000'."
    }
