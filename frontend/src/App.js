import { useState, useEffect } from "react";
import "@/App.css";
import { BrowserRouter, Routes, Route } from "react-router-dom";
import axios from "axios";
import { Button } from "@/components/ui/button";
import { Input } from "@/components/ui/input";
import { Card, CardContent, CardDescription, CardHeader, CardTitle } from "@/components/ui/card";
import { Progress } from "@/components/ui/progress";
import { Badge } from "@/components/ui/badge";
import { Loader2, Video, Download, Sparkles, Play } from "lucide-react";
import { toast } from "sonner";

const BACKEND_URL = process.env.REACT_APP_BACKEND_URL;
const API = `${BACKEND_URL}/api`;

const Home = () => {
  const [youtubeUrl, setYoutubeUrl] = useState("");
  const [loading, setLoading] = useState(false);
  const [currentJob, setCurrentJob] = useState(null);
  const [pollingInterval, setPollingInterval] = useState(null);

  const handleSubmit = async (e) => {
    e.preventDefault();
    
    if (!youtubeUrl.trim()) {
      toast.error("Please enter a YouTube URL");
      return;
    }

    try {
      setLoading(true);
      const response = await axios.post(`${API}/jobs`, {
        youtube_url: youtubeUrl
      });
      
      setCurrentJob(response.data);
      toast.success("Processing started!");
      
      // Start polling for status updates
      const interval = setInterval(async () => {
        try {
          const statusResponse = await axios.get(`${API}/jobs/${response.data.id}`);
          setCurrentJob(statusResponse.data);
          
          if (statusResponse.data.status === 'completed' || statusResponse.data.status === 'failed') {
            clearInterval(interval);
            setLoading(false);
            
            if (statusResponse.data.status === 'completed') {
              toast.success(`Created ${statusResponse.data.shorts.length} shorts successfully!`);
            } else {
              toast.error(statusResponse.data.error_message || "Processing failed");
            }
          }
        } catch (error) {
          console.error("Error polling status:", error);
        }
      }, 2000);
      
      setPollingInterval(interval);
      
    } catch (error) {
      console.error("Error creating job:", error);
      toast.error("Failed to start processing");
      setLoading(false);
    }
  };

  const handleDownload = async (videoUrl, index) => {
    try {
      // Extract filename from video URL
      const filename = videoUrl.split('/').pop();
      
      // Use the download API endpoint
      const downloadUrl = `${API}/download/${filename}`;
      
      // Fetch the video as blob
      const response = await fetch(downloadUrl);
      if (!response.ok) throw new Error('Download failed');
      
      const blob = await response.blob();
      const url = window.URL.createObjectURL(blob);
      
      // Create download link
      const link = document.createElement('a');
      link.href = url;
      link.download = `youtube_short_${index + 1}.mp4`;
      document.body.appendChild(link);
      link.click();
      
      // Cleanup
      document.body.removeChild(link);
      window.URL.revokeObjectURL(url);
      
      toast.success(`Short #${index + 1} downloaded successfully!`);
    } catch (error) {
      console.error('Download error:', error);
      toast.error('Failed to download video');
    }
  };

  const resetForm = () => {
    setYoutubeUrl("");
    setCurrentJob(null);
    setLoading(false);
    if (pollingInterval) {
      clearInterval(pollingInterval);
      setPollingInterval(null);
    }
  };

  useEffect(() => {
    return () => {
      if (pollingInterval) {
        clearInterval(pollingInterval);
      }
    };
  }, [pollingInterval]);

  return (
    <div className="min-h-screen" data-testid="home-page">
      {/* Hero Section */}
      <div className="hero-section">
        <div className="hero-overlay" />
        
        <div className="hero-content">
          <div className="text-center mb-8">
            <div className="inline-flex items-center gap-2 mb-4">
              <Video className="w-8 h-8 text-emerald-400" />
              <h1 className="text-5xl sm:text-6xl lg:text-7xl font-bold">
                YouTube Shorts Creator
              </h1>
            </div>
            <p className="text-lg sm:text-xl text-gray-300 max-w-2xl mx-auto">
              Transform any YouTube video into engaging shorts using AI-powered analysis
            </p>
          </div>

          {/* Input Form */}
          {!currentJob && (
            <Card className="max-w-3xl mx-auto glass-card" data-testid="url-input-card">
              <CardHeader>
                <CardTitle className="text-2xl flex items-center gap-2">
                  <Sparkles className="w-6 h-6 text-emerald-400" />
                  Get Started
                </CardTitle>
                <CardDescription>Paste your YouTube video URL below</CardDescription>
              </CardHeader>
              <CardContent>
                <form onSubmit={handleSubmit} className="space-y-4">
                  <div className="flex gap-3">
                    <Input
                      data-testid="youtube-url-input"
                      type="text"
                      placeholder="https://youtube.com/watch?v=..."
                      value={youtubeUrl}
                      onChange={(e) => setYoutubeUrl(e.target.value)}
                      className="flex-1 bg-gray-800/50 border-gray-700 text-white placeholder:text-gray-500"
                      disabled={loading}
                    />
                    <Button 
                      data-testid="create-shorts-button"
                      type="submit" 
                      disabled={loading}
                      className="bg-gradient-to-r from-emerald-500 to-teal-500 hover:from-emerald-600 hover:to-teal-600"
                    >
                      {loading ? (
                        <>
                          <Loader2 className="w-4 h-4 mr-2 animate-spin" />
                          Processing
                        </>
                      ) : (
                        <>Create Shorts</>
                      )}
                    </Button>
                  </div>
                </form>
              </CardContent>
            </Card>
          )}

          {/* Processing Status */}
          {currentJob && currentJob.status === 'processing' && (
            <Card className="max-w-3xl mx-auto glass-card" data-testid="processing-card">
              <CardHeader>
                <CardTitle className="flex items-center gap-2">
                  <Loader2 className="w-6 h-6 animate-spin text-emerald-400" />
                  Processing Your Video
                </CardTitle>
                <CardDescription>This may take a few minutes...</CardDescription>
              </CardHeader>
              <CardContent className="space-y-4">
                <div className="space-y-2">
                  <div className="flex justify-between text-sm">
                    <span className="text-gray-400">{currentJob.progress}</span>
                    <span className="text-emerald-400">In Progress</span>
                  </div>
                  <Progress value={45} className="h-2" data-testid="progress-bar" />
                </div>
              </CardContent>
            </Card>
          )}

          {/* Results */}
          {currentJob && currentJob.status === 'completed' && currentJob.shorts && currentJob.shorts.length > 0 && (
            <div className="max-w-6xl mx-auto" data-testid="results-section">
              <div className="flex items-center justify-between mb-6">
                <div>
                  <h2 className="text-3xl font-bold mb-2">Your Shorts Are Ready! 🎉</h2>
                  <p className="text-gray-400">Generated {currentJob.shorts.length} engaging clips</p>
                </div>
                <Button 
                  data-testid="create-another-button"
                  onClick={resetForm}
                  variant="outline"
                  className="border-emerald-500 text-emerald-400 hover:bg-emerald-500/10"
                >
                  Create Another
                </Button>
              </div>

              <div className="grid grid-cols-1 md:grid-cols-2 lg:grid-cols-3 gap-6">
                {currentJob.shorts.map((short, index) => (
                  <Card key={short.id} className="glass-card overflow-hidden" data-testid={`short-card-${index}`}>
                    <CardHeader className="pb-3">
                      <div className="flex items-center justify-between">
                        <CardTitle className="text-lg">Short #{index + 1}</CardTitle>
                        <Badge variant="secondary" className="bg-emerald-500/20 text-emerald-400">
                          {short.duration.toFixed(1)}s
                        </Badge>
                      </div>
                    </CardHeader>
                    <CardContent className="space-y-4">
                      <div className="relative aspect-video bg-gray-900 rounded-lg overflow-hidden">
                        <video 
                          data-testid={`video-player-${index}`}
                          controls 
                          className="w-full h-full object-cover"
                          src={`${BACKEND_URL}${short.video_url}`}
                        >
                          Your browser does not support the video tag.
                        </video>
                      </div>
                      
                      <div className="space-y-2">
                        <p className="text-sm text-gray-400 line-clamp-3">{short.transcript_text}</p>
                        {short.score > 0 && (
                          <Badge variant="outline" className="text-xs">
                            Score: {short.score.toFixed(1)}
                          </Badge>
                        )}
                      </div>

                      <Button 
                        data-testid={`download-button-${index}`}
                        onClick={() => handleDownload(short.video_url, index)}
                        className="w-full bg-gradient-to-r from-emerald-500 to-teal-500 hover:from-emerald-600 hover:to-teal-600"
                      >
                        <Download className="w-4 h-4 mr-2" />
                        Download
                      </Button>
                    </CardContent>
                  </Card>
                ))}
              </div>
            </div>
          )}

          {/* Error State */}
          {currentJob && currentJob.status === 'failed' && (
            <Card className="max-w-3xl mx-auto glass-card border-red-500/50" data-testid="error-card">
              <CardHeader>
                <CardTitle className="text-red-400">Processing Failed</CardTitle>
                <CardDescription className="text-gray-400">
                  {currentJob.error_message || "An error occurred while processing your video"}
                </CardDescription>
              </CardHeader>
              <CardContent>
                <Button 
                  data-testid="try-again-button"
                  onClick={resetForm}
                  className="bg-gradient-to-r from-emerald-500 to-teal-500 hover:from-emerald-600 hover:to-teal-600"
                >
                  Try Again
                </Button>
              </CardContent>
            </Card>
          )}
        </div>
      </div>
    </div>
  );
};

function App() {
  return (
    <div className="App">
      <BrowserRouter>
        <Routes>
          <Route path="/" element={<Home />} />
        </Routes>
      </BrowserRouter>
    </div>
  );
}

export default App;