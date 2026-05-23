from Models.llm_loads import llm_models
from dotenv import load_dotenv
load_dotenv(r"C:\Users\vansh\OneDrive\Desktop\RURAL_HEALTHCARE_AI\.env")
from langchain_core.output_parsers import StrOutputParser
from langchain_core.prompts import PromptTemplate
from langchain_core.runnables import RunnableSequence
parser=StrOutputParser()


prompt = PromptTemplate(template="""You are an emergency medical response expert.
Based on the medical report below decide:

1. Emergency Level:
   - Critical / High / Medium / Low

2. Immediate Action:
   - What patient should do right now

3. Hospital Visit:
   - Required immediately / Within 24 hours / Not required

4. Emergency Instructions:
   - Step by step what to do now

Important:
- Be very precise
- Human life is priority
- Always err on side of caution
- Give clear simple instructions
                        


Medical Report:
{medical_report}""",input_variables=["medical_report"])
chain = RunnableSequence(prompt,llm_models,parser)

def emergency_agent(medicine_report):
    emergency_result=chain.invoke({"medical_report" : medicine_report})
    if "Critical" in emergency_result:
        print("\n 🚨EMERGENCY SITUATION IS CRITICAL🚨 \n Please visit a doctor \n Call Ambulance immediately - 108 \n Call Hospital right now - 104 \n call police if needed - 100 ")
    if "high" in emergency_result:
        print("\n High emergency \n Visit Hospital within 24 hours \n Call Hospital - 104 ")
        

    if "medium" in emergency_result:
        print("\n Medium Emergency, Follow the medicine ,if not cure please visit doctor")
        

    if "low" in emergency_result:
        print("\n low emergency \n Take rest Follow the instruction and Guidence \n Follow home remedies \n Monitor symptom carefully")


    return emergency_result

