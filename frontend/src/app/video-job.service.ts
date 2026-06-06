import { HttpClient } from '@angular/common/http';
import { Injectable } from '@angular/core';
import { Observable } from 'rxjs';
import { environment } from '../environments/environment';

export interface VideoJob {
  id: number;
  title: string;
  theme: string;
  prompt: string;
  voiceover: string;
  status: 'queued' | 'running' | 'completed' | 'failed';
  trigger: 'ondemand' | 'daily';
  video_url: string | null;
  error: string;
  created_at: string;
}

@Injectable({ providedIn: 'root' })
export class VideoJobService {
  constructor(private http: HttpClient) {}

  list(): Observable<VideoJob[]> {
    return this.http.get<VideoJob[]>(`${environment.apiBaseUrl}/video-jobs/`);
  }

  create(payload: Partial<VideoJob>): Observable<VideoJob> {
    return this.http.post<VideoJob>(`${environment.apiBaseUrl}/video-jobs/`, payload);
  }
}
