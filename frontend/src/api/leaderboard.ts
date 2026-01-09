import { apiCall } from './client'

export interface LeaderboardEntry {
  rank: number
  username: string
  display_name: string
  score: number
  wins: number
  losses: number
  draws: number
  total_games: number
  submission_id: string
  language: string
  last_updated: string
}

export async function getLeaderboard(): Promise<LeaderboardEntry[]> {
  return apiCall<LeaderboardEntry[]>('/api/leaderboard')
}

