from fastapi import FastAPI, APIRouter, HTTPException, BackgroundTasks
from fastapi.staticfiles import StaticFiles
from fastapi.responses import FileResponse
from dotenv import load_dotenv
from starlette.middleware.cors import CORSMiddleware
from motor.motor_asyncio import AsyncIOMotorClient
import os
import logging
from pathlib import Path
from pydantic import BaseModel, Field, ConfigDict
from typing import List, Optional
import uuid
from datetime import datetime, timezone
import yt_dlp
import whisper
import subprocess
import json
import re
from collections import Counter

ROOT_DIR = Path(__file__).parent
load_dotenv(ROOT_DIR / '.env')

# MongoDB connection
mongo_url = os.environ['MONGO_URL']
client = AsyncIOMotorClient(mongo_url)
db = client[os.environ['DB_NAME']]

# Create directories for storing videos
VIDEOS_DIR = ROOT_DIR / 'videos'
SHORTS_DIR = ROOT_DIR / 'shorts'
VIDEOS_DIR.mkdir(exist_ok=True)
SHORTS_DIR.mkdir(exist_ok=True)

# Load Whisper model (using base model for balance between speed and accuracy)
logger = logging.getLogger(__name__)
try:
    WHISPER_MODEL = whisper.load_model("base")
    logger.info("Whisper model loaded successfully")
except Exception as e:
    logger.error(f"Failed to load Whisper model: {e}")
    WHISPER_MODEL = None

# Create the main app without a prefix
app = FastAPI()

# Mount static files for serving videos
app.mount("/shorts", StaticFiles(directory=str(SHORTS_DIR)), name="shorts")

# Create a router with the /api prefix
api_router = APIRouter(prefix="/api")

# Define Models
class Short(BaseModel):
    model_config = ConfigDict(extra="ignore")
    id: str = Field(default_factory=lambda: str(uuid.uuid4()))
    start_time: float
    end_time: float
    duration: float
    transcript_text: str
    video_url: str
    score: float = 0.0

class Job(BaseModel):
    model_config = ConfigDict(extra="ignore")
    id: str = Field(default_factory=lambda: str(uuid.uuid4()))
    youtube_url: str
    status: str = "pending"  # pending, processing, completed, failed
    progress: str = ""
    error_message: Optional[str] = None
    shorts: List[Short] = []
    created_at: datetime = Field(default_factory=lambda: datetime.now(timezone.utc))
    completed_at: Optional[datetime] = None

class JobCreate(BaseModel):
    youtube_url: str

class JobResponse(BaseModel):
    model_config = ConfigDict(extra="ignore")
    id: str
    youtube_url: str
    status: str
    progress: str
    error_message: Optional[str] = None
    shorts: List[Short] = []
    created_at: datetime
    completed_at: Optional[datetime] = None

# Helper functions
def download_youtube_video(url: str, output_path: str) -> str:
    """Download YouTube video and return the file path"""
    ydl_opts = {
        'format': 'best[ext=mp4]/best',
        'outtmpl': output_path,
        'quiet': True,
        'no_warnings': True,
    }
    
    with yt_dlp.YoutubeDL(ydl_opts) as ydl:
        ydl.download([url])
    
    return output_path

def extract_audio(video_path: str, audio_path: str) -> str:
    """Extract audio from video using ffmpeg"""
    cmd = [
        'ffmpeg', '-i', video_path,
        '-vn', '-acodec', 'pcm_s16le',
        '-ar', '16000', '-ac', '1',
        audio_path, '-y'
    ]
    subprocess.run(cmd, check=True, capture_output=True)
    return audio_path

def transcribe_audio(audio_path: str) -> dict:
    """Transcribe audio using Whisper and return segments with timestamps"""
    if WHISPER_MODEL is None:
        raise Exception("Whisper model not loaded")
    
    result = WHISPER_MODEL.transcribe(audio_path, word_timestamps=True)
    return result

def analyze_segments(transcription: dict, min_duration: float = 20.0, max_duration: float = 30.0) -> List[dict]:
    """Analyze transcription and identify interesting segments"""
    segments = transcription.get('segments', [])
    if not segments:
        return []
    
    # Keywords that indicate interesting content
    exciting_keywords = [
        'amazing', 'incredible', 'wow', 'awesome', 'fantastic', 'best', 'great',
        'important', 'must', 'secret', 'tip', 'trick', 'hack', 'discover',
        'reveal', 'shocking', 'crazy', 'unbelievable', 'perfect', 'ultimate'
    ]
    
    scored_segments = []
    
    # Analyze each segment
    for i, segment in enumerate(segments):
        text = segment['text'].lower()
        start = segment['start']
        end = segment['end']
        
        # Calculate score based on various factors
        score = 0.0
        
        # Check for exciting keywords
        for keyword in exciting_keywords:
            if keyword in text:
                score += 2.0
        
        # Check for questions (often interesting)
        if '?' in segment['text']:
            score += 1.5
        
        # Check for exclamation marks
        score += segment['text'].count('!') * 1.0
        
        # Prefer segments with more words (more content)
        word_count = len(text.split())
        if word_count > 10:
            score += 1.0
        
        scored_segments.append({
            'start': start,
            'end': end,
            'text': segment['text'],
            'score': score,
            'index': i
        })
    
    # Sort by score
    scored_segments.sort(key=lambda x: x['score'], reverse=True)
    
    # Create clips of appropriate duration
    clips = []
    used_segments = set()
    
    for segment in scored_segments:
        if len(clips) >= 7:  # Maximum 7 shorts
            break
        
        if segment['index'] in used_segments:
            continue
        
        # Try to expand segment to meet duration requirements
        start_idx = segment['index']
        end_idx = segment['index']
        
        # Expand forward and backward to reach target duration
        while end_idx < len(segments) - 1:
            current_duration = segments[end_idx]['end'] - segments[start_idx]['start']
            if current_duration >= min_duration:
                break
            end_idx += 1
        
        # Check if we have a valid duration
        clip_start = segments[start_idx]['start']
        clip_end = segments[end_idx]['end']
        clip_duration = clip_end - clip_start
        
        if clip_duration < min_duration:
            continue
        
        # Trim if too long
        if clip_duration > max_duration:
            clip_end = clip_start + max_duration
        
        # Collect all text in this clip
        clip_text = ' '.join(
            segments[i]['text'] for i in range(start_idx, end_idx + 1)
            if i < len(segments)
        )
        
        clips.append({
            'start': clip_start,
            'end': clip_end,
            'duration': clip_end - clip_start,
            'text': clip_text,
            'score': segment['score']
        })
        
        # Mark segments as used
        for i in range(start_idx, end_idx + 1):
            used_segments.add(i)
    
    # If we don't have enough clips, create some from unused segments
    if len(clips) < 5:
        for i, segment in enumerate(segments):
            if len(clips) >= 7:
                break
            
            if i in used_segments:
                continue
            
            # Try to create a clip starting from this segment
            start_idx = i
            end_idx = i
            
            while end_idx < len(segments) - 1:
                current_duration = segments[end_idx]['end'] - segments[start_idx]['start']
                if current_duration >= min_duration:
                    break
                end_idx += 1
            
            clip_start = segments[start_idx]['start']
            clip_end = segments[end_idx]['end']
            clip_duration = clip_end - clip_start
            
            if clip_duration >= min_duration:
                if clip_duration > max_duration:
                    clip_end = clip_start + max_duration
                
                clip_text = ' '.join(
                    segments[j]['text'] for j in range(start_idx, end_idx + 1)
                    if j < len(segments)
                )
                
                clips.append({
                    'start': clip_start,
                    'end': clip_end,
                    'duration': clip_end - clip_start,
                    'text': clip_text,
                    'score': 0.5
                })
                
                for j in range(start_idx, end_idx + 1):
                    used_segments.add(j)
    
    return clips[:7]  # Return maximum 7 clips

def create_video_clip(input_video: str, output_video: str, start_time: float, end_time: float) -> str:
    """Create a video clip from the original video"""
    cmd = [
        'ffmpeg', '-i', input_video,
        '-ss', str(start_time),
        '-to', str(end_time),
        '-c:v', 'libx264', '-c:a', 'aac',
        '-preset', 'fast',
        output_video, '-y'
    ]
    subprocess.run(cmd, check=True, capture_output=True)
    return output_video

async def update_job_status(job_id: str, status: str, progress: str = "", error: str = None):
    """Update job status in database"""
    update_data = {
        'status': status,
        'progress': progress
    }
    if error:
        update_data['error_message'] = error
    if status == 'completed':
        update_data['completed_at'] = datetime.now(timezone.utc).isoformat()
    
    await db.jobs.update_one(
        {'id': job_id},
        {'$set': update_data}
    )

async def process_video(job_id: str, youtube_url: str):
    """Background task to process video"""
    try:
        # Update status: downloading
        await update_job_status(job_id, 'processing', 'Downloading video...')
        
        video_filename = f"{job_id}.mp4"
        video_path = str(VIDEOS_DIR / video_filename)
        download_youtube_video(youtube_url, video_path)
        
        # Update status: extracting audio
        await update_job_status(job_id, 'processing', 'Extracting audio...')
        audio_path = str(VIDEOS_DIR / f"{job_id}.wav")
        extract_audio(video_path, audio_path)
        
        # Update status: transcribing
        await update_job_status(job_id, 'processing', 'Transcribing audio with AI...')
        transcription = transcribe_audio(audio_path)
        
        # Update status: analyzing
        await update_job_status(job_id, 'processing', 'Analyzing and finding best moments...')
        interesting_clips = analyze_segments(transcription)
        
        if not interesting_clips:
            await update_job_status(job_id, 'failed', error='No suitable segments found')
            return
        
        # Update status: creating shorts
        await update_job_status(job_id, 'processing', f'Creating {len(interesting_clips)} shorts...')
        
        shorts = []
        for i, clip in enumerate(interesting_clips):
            short_filename = f"{job_id}_short_{i+1}.mp4"
            short_path = str(SHORTS_DIR / short_filename)
            
            create_video_clip(
                video_path,
                short_path,
                clip['start'],
                clip['end']
            )
            
            short = Short(
                start_time=clip['start'],
                end_time=clip['end'],
                duration=clip['duration'],
                transcript_text=clip['text'],
                video_url=f"/shorts/{short_filename}",
                score=clip['score']
            )
            shorts.append(short.model_dump())
        
        # Update job with shorts and mark as completed
        await db.jobs.update_one(
            {'id': job_id},
            {
                '$set': {
                    'status': 'completed',
                    'progress': 'Processing complete!',
                    'shorts': shorts,
                    'completed_at': datetime.now(timezone.utc).isoformat()
                }
            }
        )
        
        # Clean up temporary files
        if os.path.exists(audio_path):
            os.remove(audio_path)
        if os.path.exists(video_path):
            os.remove(video_path)
        
    except Exception as e:
        logger.error(f"Error processing video: {str(e)}")
        await update_job_status(job_id, 'failed', error=str(e))

# API Routes
@api_router.get("/")
async def root():
    return {"message": "YouTube Shorts Creator API"}

@api_router.post("/jobs", response_model=JobResponse)
async def create_job(job_input: JobCreate, background_tasks: BackgroundTasks):
    """Create a new job to process a YouTube video"""
    job = Job(youtube_url=job_input.youtube_url)
    
    # Save to database
    job_dict = job.model_dump()
    job_dict['created_at'] = job_dict['created_at'].isoformat()
    await db.jobs.insert_one(job_dict)
    
    # Start background processing
    background_tasks.add_task(process_video, job.id, job.youtube_url)
    
    return JobResponse(**job.model_dump())

@api_router.get("/jobs/{job_id}", response_model=JobResponse)
async def get_job(job_id: str):
    """Get job status and results"""
    job = await db.jobs.find_one({'id': job_id}, {'_id': 0})
    
    if not job:
        raise HTTPException(status_code=404, detail="Job not found")
    
    # Convert timestamp strings back to datetime
    if isinstance(job.get('created_at'), str):
        job['created_at'] = datetime.fromisoformat(job['created_at'])
    if job.get('completed_at') and isinstance(job['completed_at'], str):
        job['completed_at'] = datetime.fromisoformat(job['completed_at'])
    
    return JobResponse(**job)

@api_router.get("/jobs", response_model=List[JobResponse])
async def get_all_jobs():
    """Get all jobs"""
    jobs = await db.jobs.find({}, {'_id': 0}).sort('created_at', -1).to_list(100)
    
    for job in jobs:
        if isinstance(job.get('created_at'), str):
            job['created_at'] = datetime.fromisoformat(job['created_at'])
        if job.get('completed_at') and isinstance(job['completed_at'], str):
            job['completed_at'] = datetime.fromisoformat(job['completed_at'])
    
    return [JobResponse(**job) for job in jobs]

@api_router.get("/download/{filename}")
async def download_short(filename: str):
    """Download a short video file"""
    file_path = SHORTS_DIR / filename
    
    if not file_path.exists():
        raise HTTPException(status_code=404, detail="File not found")
    
    return FileResponse(
        path=str(file_path),
        media_type='video/mp4',
        filename=filename,
        headers={
            'Content-Disposition': f'attachment; filename="{filename}"'
        }
    )

# Include the router in the main app
app.include_router(api_router)

app.add_middleware(
    CORSMiddleware,
    allow_credentials=True,
    allow_origins=os.environ.get('CORS_ORIGINS', '*').split(','),
    allow_methods=["*"],
    allow_headers=["*"],
)

# Configure logging
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s'
)

@app.on_event("shutdown")
async def shutdown_db_client():
    client.close()