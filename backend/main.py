
from fastapi import FastAPI, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel, EmailStr
from typing import Optional
from datetime import datetime, timezone
import uuid, re

app = FastAPI(title="AetherIQ Sales Intelligence API", version="0.1.0")
app.add_middleware(CORSMiddleware, allow_origins=["*"], allow_credentials=True, allow_methods=["*"], allow_headers=["*"])

leads = [
 {"id":"LD-1042","name":"Sarah Chen","title":"VP of Engineering","company":"Northstar Labs","email":"sarah@northstarlabs.io","industry":"SaaS","employees":240,"location":"Austin, TX","source":"Website inbound","status":"Qualified","score":94,"value":48000,"last_touch":"2 hours ago","tags":["High intent","AI-ready"],"website":"northstarlabs.io","notes":"Scaling product engineering team; evaluating automation."},
 {"id":"LD-1041","name":"Marcus Reed","title":"Head of Operations","company":"Vertex Commerce","email":"marcus@vertexcommerce.com","industry":"E-commerce","employees":520,"location":"New York, NY","source":"LinkedIn","status":"Contacted","score":87,"value":36000,"last_touch":"Yesterday","tags":["Decision maker"],"website":"vertexcommerce.com","notes":"Interested in streamlining lead-to-order workflows."},
 {"id":"LD-1040","name":"Priya Kapoor","title":"Founder & CEO","company":"Clarity Health","email":"priya@clarityhealth.co","industry":"Healthcare","employees":85,"location":"Chicago, IL","source":"Referral","status":"New","score":82,"value":54000,"last_touch":"Never","tags":["Founder","Fast-growing"],"website":"clarityhealth.co","notes":"Looking to improve patient support operations."},
 {"id":"LD-1039","name":"Daniel Foster","title":"CTO","company":"Apex Manufacturing","email":"daniel@apexmfg.com","industry":"Manufacturing","employees":1200,"location":"Denver, CO","source":"Outbound research","status":"Proposal","score":76,"value":72000,"last_touch":"3 days ago","tags":["Enterprise"],"website":"apexmfg.com","notes":"Exploring AI for supply chain visibility."},
 {"id":"LD-1038","name":"Elena Petrova","title":"Director, Growth","company":"Brightpath Digital","email":"elena@brightpath.digital","industry":"IT Services","employees":64,"location":"Miami, FL","source":"Conference","status":"New","score":68,"value":24000,"last_touch":"Never","tags":["Agency"],"website":"brightpath.digital","notes":"Agency wants predictable qualified pipeline."},
 {"id":"LD-1037","name":"James Okafor","title":"Sales Director","company":"Orbit Finance","email":"james@orbitfinance.io","industry":"FinTech","employees":310,"location":"Atlanta, GA","source":"Partner","status":"Won","score":98,"value":65000,"last_touch":"1 week ago","tags":["Customer","Expansion"],"website":"orbitfinance.io","notes":"Potential expansion opportunity."}
]
activity=[]
def log(agent, message, status="Completed"):
    activity.insert(0, {"id":str(uuid.uuid4())[:8],"agent":agent,"message":message,"status":status,"time":datetime.now(timezone.utc).isoformat()})

class LeadIn(BaseModel):
    name:str; title:str=""; company:str; email:str=""; industry:str="Other"; employees:int=50
    location:str=""; source:str="Manual"; website:str=""; notes:str=""
class ActionIn(BaseModel):
    lead_id:str
    context:Optional[str]=None

@app.get("/api/health")
def health(): return {"status":"ok","service":"AetherIQ"}
@app.get("/api/dashboard")
def dashboard():
    return {"leads":leads,"activity":activity[:8],"metrics":{"total":len(leads),"qualified":sum(x["status"] in ["Qualified","Proposal","Won"] for x in leads),"pipeline":sum(x["value"] for x in leads if x["status"]!="Won"),"avg_score":round(sum(x["score"] for x in leads)/len(leads))}}
@app.get("/api/leads")
def get_leads(): return leads
@app.post("/api/leads")
def create_lead(data:LeadIn):
    item=data.model_dump(); item.update(id=f"LD-{1000+len(leads)+1}",status="New",score=50,value=18000,last_touch="Never",tags=["New lead"])
    leads.insert(0,item); log("CRM Update Agent",f"Created lead record for {item['company']}")
    return item
def get_lead(lead_id):
    item=next((x for x in leads if x["id"]==lead_id),None)
    if not item: raise HTTPException(404,"Lead not found")
    return item

@app.post("/api/agents/research")
def research(data:ActionIn):
    x=get_lead(data.lead_id)
    result={"company_snapshot":f"{x['company']} operates in {x['industry']} with an estimated team size of {x['employees']} employees.","signals":["Company profile captured","Potential workflow automation fit identified","Decision-maker contact supplied in CRM"],"opportunities":[f"Explore AI workflow automation for {x['industry'].lower()} operations","Offer a discovery workshop for the {x['title']} team"],"data_quality":"Demo profile — verify all details against trusted sources"}
    log("Lead Research Agent",f"Compiled lead brief for {x['company']}")
    return result
@app.post("/api/agents/intelligence")
def intelligence(data:ActionIn):
    x=get_lead(data.lead_id)
    result={"summary":f"{x['company']} is a {x['industry']} prospect with {x['employees']} employees. The supplied notes indicate: {x['notes'] or 'No discovery notes yet.'}","fit":"Strong" if x["employees"]>100 else "Emerging","pain_points":["Manual handoffs between teams","Limited visibility across the sales funnel","Repetitive research and reporting"],"recommended_angle":f"Position a measurable AI automation pilot for {x['industry']} workflows.","caveat":"Illustrative analysis based on CRM inputs, not verified external intelligence."}
    log("Company Intelligence Agent",f"Generated account brief for {x['company']}")
    return result
@app.post("/api/agents/score")
def score(data:ActionIn):
    x=get_lead(data.lead_id)
    score=min(99, 35 + (25 if x["employees"]>200 else 15 if x["employees"]>75 else 8) + (20 if x["source"] in ["Website inbound","Referral","Partner"] else 12) + (15 if x["title"] and any(k in x["title"].lower() for k in ["ceo","founder","vp","cto","director","head"]) else 5) + (10 if x["notes"] else 0))
    x["score"]=score
    x["status"]="Qualified" if score>=80 and x["status"]=="New" else x["status"]
    band="Priority" if score>=85 else "Nurture" if score>=65 else "Develop"
    result={"score":score,"band":band,"rationale":[f"Company size: {x['employees']} employees","Source: "+x["source"],"Role seniority: "+(x["title"] or "Not supplied"),"CRM notes: "+("available" if x["notes"] else "missing")],"next_best_action":"Book a 20-minute discovery call" if score>=80 else "Enrich account details and nurture"}
    log("Lead Scoring Agent",f"Scored {x['company']} at {score}/100")
    return result
@app.post("/api/agents/proposal")
def proposal(data:ActionIn):
    x=get_lead(data.lead_id)
    result={"subject":f"AI automation opportunity for {x['company']}","body":f"""Hi {x['name'].split()[0]},\n\nBased on your role as {x['title']} at {x['company']}, I thought it may be useful to explore how a focused AI automation initiative could support your {x['industry']} workflows.\n\nA practical starting point could include:\n• A short discovery session to map the highest-friction workflow\n• A scoped pilot with clear success measures\n• A review of outcomes and a roadmap for next steps\n\nWould you be open to a 20-minute conversation next week?\n\nBest,\nYour Growth Team""","scope":["Discovery workshop","Workflow opportunity mapping","Pilot recommendation"],"estimated_value":x["value"],"disclaimer":"Draft generated from demo CRM fields. Review claims, scope and pricing before sending."}
    log("Proposal Generator Agent",f"Drafted personalized outreach for {x['company']}")
    return result
@app.post("/api/agents/followup")
def followup(data:ActionIn):
    x=get_lead(data.lead_id)
    result={"channel":"Email","timing":"Suggested: 2 business days after last meaningful touch","subject":f"Quick follow-up — {x['company']}","message":f"Hi {x['name'].split()[0]}, just circling back on the idea of exploring AI automation for {x['company']}. Would a short discovery call next week be useful? Happy to work around your schedule.","guardrails":["Human approval required before sending","Respect opt-out and contact preferences","Do not send if consent or lawful basis is missing"]}
    log("Follow-up Agent",f"Prepared follow-up draft for {x['company']}","Awaiting approval")
    return result
@app.post("/api/agents/crm")
def crm(data:ActionIn):
    x=get_lead(data.lead_id)
    x["last_touch"]="Just now"; x["tags"]=list(dict.fromkeys(x.get("tags",[])+["AI reviewed"]))
    log("CRM Update Agent",f"Updated CRM timeline and tags for {x['company']}")
    return {"updated":True,"lead":x,"changes":["Last touch timestamp refreshed","AI reviewed tag added","Agent activity logged"]}
