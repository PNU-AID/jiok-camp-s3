/**
 * 리플레이 이벤트 타입
 */

export interface ReplayEvent {
  event: string
  timestamp: string
  [key: string]: any
}

export interface GameInitEvent extends ReplayEvent {
  event: 'GAME_INIT'
  game_id: string
  players: Array<{
    id: number
    name: string
    submission_id: string
  }>
  map: {
    width: number
    height: number
    tiles: number[][]
  }
  config: {
    max_turns: number
    turn_timeout: number
  }
}

export interface TurnStartEvent extends ReplayEvent {
  event: 'TURN_START'
  turn: number
}

export interface ActionEvent extends ReplayEvent {
  event: 'ACTION'
  turn: number
  player_id: number
  action: string
  params: any
}

export interface StateUpdateEvent extends ReplayEvent {
  event: 'STATE_UPDATE'
  turn: number
  players: Array<{
    id: number
    hp: number
    position: { x: number; y: number }
  }>
}

export interface TurnEndEvent extends ReplayEvent {
  event: 'TURN_END'
  turn: number
}

export interface GameEndEvent extends ReplayEvent {
  event: 'GAME_END'
  winner: number
  result: string
  total_turns: number
}

