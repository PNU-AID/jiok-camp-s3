import { createBrowserRouter } from 'react-router-dom'
import Layout from './layout'
import Login from '../pages/Login'
import Dashboard from '../pages/Dashboard'
import Submissions from '../pages/Submissions'
import Replay from '../pages/Replay'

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
        path: 'submissions',
        element: <Submissions />,
      },
      {
        path: 'replay/:gameId',
        element: <Replay />,
      },
    ],
  },
])

