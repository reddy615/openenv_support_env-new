from fastapi import FastAPI
from support_env.env import SupportTicketTriageEnv

app = FastAPI()
env = SupportTicketTriageEnv()

@app.get("/")
def home():
    return {"message": "OpenEnv running"}

@app.post("/reset")
def reset():
    return env.reset()

@app.post("/step")
def step(action: dict):
    return env.step(action)

@app.get("/state")
def state():
    return env.state()
