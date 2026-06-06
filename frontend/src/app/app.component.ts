import { CommonModule } from '@angular/common';
import { Component, OnInit } from '@angular/core';
import { FormsModule } from '@angular/forms';
import { VideoJob, VideoJobService } from './video-job.service';

@Component({
  selector: 'app-root',
  standalone: true,
  imports: [CommonModule, FormsModule],
  templateUrl: './app.component.html',
  styleUrl: './app.component.css'
})
export class AppComponent implements OnInit {
  jobs: VideoJob[] = [];
  loading = false;
  form: Pick<VideoJob, 'title' | 'theme' | 'prompt' | 'voiceover' | 'trigger'> = {
    title: 'Pixora Motivational Reel',
    theme: 'Focus',
    prompt: '',
    voiceover: '',
    trigger: 'ondemand'
  };

  constructor(private jobsApi: VideoJobService) {}

  ngOnInit(): void {
    this.refresh();
    window.setInterval(() => this.refresh(), 15000);
  }

  refresh(): void {
    this.jobsApi.list().subscribe((jobs) => (this.jobs = jobs));
  }

  createJob(): void {
    this.loading = true;
    this.jobsApi.create(this.form).subscribe({
      next: () => {
        this.loading = false;
        this.refresh();
      },
      error: () => (this.loading = false)
    });
  }
}
