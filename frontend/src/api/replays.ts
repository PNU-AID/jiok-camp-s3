import { apiCall } from './client'

export interface ReplayMetadata {
  game_id: string
  players: Array<{
    id: number
    name: string
    submission_id: string
  }>
  winner: number
  total_turns: number
  created_at: string
}

export async function getReplayMetadata(gameId: string): Promise<ReplayMetadata> {
  return apiCall<ReplayMetadata>(`/api/replays/${gameId}/metadata`)
}

export async function downloadReplay(gameId: string): Promise<string> {
  // TODO: 실제 JSONL 다운로드
  const response = await fetch(`/api/replays/${gameId}`)
  return response.text()
}

