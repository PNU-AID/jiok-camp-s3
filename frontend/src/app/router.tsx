import { createBrowserRouter } from 'react-router-dom'
import Layout from './layout'
import Login from '../pages/Login'
import Dashboard from '../pages/Dashboard'
import Me from '../pages/Me'
import Submissions from '../pages/Submissions'
import Leaderboard from '../pages/Leaderboard'
import Replay from '../pages/Replay'
import Docs from '../pages/Docs'

export const router = createBrowserRouter([
  {
    path: '/login',
    element: <Login />,
  },
  {
    path: '/',
    element: <Layout />,
    children: [
      {
        index: true,
        element: <Dashboard />,
      },
      {
        path: 'dashboard',
        element: <Dashboard />,
      },
      {
        path: 'me',
        element: <Me />,
      },
      {
        path: 'submissions',
        element: <Submissions />,
      },
      {
        path: 'leaderboard',
        element: <Leaderboard />,
      },
      {
        path: 'replay/:gameId',
        element: <Replay />,
      },
      {
        path: 'docs/:slug',
        element: <Docs />,
      },
    ],
  },
])

