import asyncio
import time
from typing import Callable, Any, Dict
from asyncio import Queue
from src.config.settings import settings
from src.core.logging import get_logger


logger = get_logger(__name__)


class QueueService:
    def __init__(self):
        self.queue = Queue()
        self.retry_attempts = settings.retry_attempts
        self.active_jobs = {}

    async def submit_job(self, job_func: Callable, *args, job_id: str = None, **kwargs) -> str:
        """
        Submit a job to be processed with retry mechanism
        """
        if job_id is None:
            import uuid
            job_id = str(uuid.uuid4())
        
        job_info = {
            "job_id": job_id,
            "job_func": job_func,
            "args": args,
            "kwargs": kwargs,
            "attempts": 0,
            "status": "pending",
            "created_at": time.time(),
            "started_at": None,
            "completed_at": None,
            "error_message": None
        }
        
        self.active_jobs[job_id] = job_info
        await self.queue.put(job_info)
        
        logger.info(f"Job {job_id} submitted to queue")
        return job_id

    async def process_queue(self):
        """
        Process jobs from the queue with retry mechanism
        """
        while True:
            try:
                job_info = await self.queue.get()
                
                job_info["status"] = "in_progress"
                job_info["started_at"] = time.time()
                
                logger.info(f"Processing job {job_info['job_id']}, attempt {job_info['attempts'] + 1}")
                
                try:
                    # Execute the job function
                    result = await job_info["job_func"](*job_info["args"], **job_info["kwargs"])
                    
                    # Mark as completed
                    job_info["status"] = "completed"
                    job_info["completed_at"] = time.time()
                    job_info["result"] = result
                    
                    logger.info(f"Job {job_info['job_id']} completed successfully")
                    
                except Exception as e:
                    job_info["attempts"] += 1
                    error_msg = str(e)
                    job_info["error_message"] = error_msg
                    
                    if job_info["attempts"] < self.retry_attempts:
                        logger.warning(f"Job {job_info['job_id']} failed (attempt {job_info['attempts']}), retrying...")
                        
                        # Update status to reflect retry
                        job_info["status"] = "retrying"
                        
                        # Put the job back in the queue after a delay
                        await asyncio.sleep(2 ** job_info["attempts"])  # Exponential backoff
                        await self.queue.put(job_info)
                    else:
                        job_info["status"] = "failed"
                        job_info["completed_at"] = time.time()
                        logger.error(f"Job {job_info['job_id']} failed after {self.retry_attempts} attempts: {error_msg}")
                
                self.queue.task_done()
                
            except Exception as e:
                logger.error(f"Error processing queue: {str(e)}")
                await asyncio.sleep(1)  # Brief pause before continuing

    async def get_job_status(self, job_id: str) -> Dict[str, Any]:
        """
        Get the status of a specific job
        """
        if job_id not in self.active_jobs:
            return {
                "job_id": job_id,
                "status": "not_found",
                "error": "Job not found"
            }
        
        job_info = self.active_jobs[job_id]
        
        # Calculate execution time if completed
        execution_time = None
        if job_info["completed_at"]:
            execution_time = round(job_info["completed_at"] - job_info["created_at"], 2)
        
        return {
            "job_id": job_info["job_id"],
            "status": job_info["status"],
            "attempts": job_info["attempts"],
            "created_at": job_info["created_at"],
            "started_at": job_info["started_at"],
            "completed_at": job_info["completed_at"],
            "execution_time": execution_time,
            "error_message": job_info.get("error_message"),
            "result": job_info.get("result")
        }

    async def start_processing(self):
        """
        Start the queue processing in the background
        """
        logger.info("Starting queue processor...")
        asyncio.create_task(self.process_queue())


# Global instance
queue_service = QueueService()