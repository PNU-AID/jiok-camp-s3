/**
 * 리플레이 파서 (JSONL 형식)
 * 스텁 구현
 */

import type { ReplayEvent } from './types'

export function parseReplay(jsonlData: string): ReplayEvent[] {
  if (!jsonlData) {
    return []
  }

  const lines = jsonlData.trim().split('\n')
  const events: ReplayEvent[] = []

  for (const line of lines) {
    if (!line.trim()) continue

    try {
      const event = JSON.parse(line)
      events.push(event)
    } catch (err) {
      console.error('Failed to parse line:', line, err)
    }
  }

  return events
}

export function getEventsByType(events: ReplayEvent[], eventType: string): ReplayEvent[] {
  return events.filter((e) => e.event === eventType)
}

export function getEventsByTurn(events: ReplayEvent[], turn: number): ReplayEvent[] {
  return events.filter((e) => 'turn' in e && e.turn === turn)
}

