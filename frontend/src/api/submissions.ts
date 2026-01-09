import { apiCall, apiUpload } from './client'

export interface Submission {
  id: string
  filename: string
  status: string
  language: string
  created_at: string
  is_main: boolean
  score?: number
  rank?: number
  error?: string
}

export async function submitCode(file: File) {
  return apiUpload('/api/submissions', file)
}

export async function getSubmissions(): Promise<Submission[]> {
  return apiCall<Submission[]>('/api/submissions')
}

export async function selectMainSubmission(submissionId: string) {
  return apiCall(`/api/submissions/${submissionId}/select-main`, {
    method: 'POST',
  })
}

