from fastapi import FastAPI, Query
from client.rq_client import queue
from queues.workers import process_query

app = FastAPI()

@app.get("/")
def root():
    return { "status" :"Server is running" }


@app.post("/chat")
def chat(
    query:str = Query(..., descrption="The chat query of the user")
):
    print(f"Query is {query}")
    job = queue.enqueue(process_query, query)
    return {
        "status" : "Job enqueued",
        "jobId" : job.id
    }

@app.get("/job-status")
def jobStatus(job_id:str = Query(..., description="The queue job id")):
    job = queue.fetch_job(job_id=job_id)
    result = job.return_value()

    return{
        "result":result
    }