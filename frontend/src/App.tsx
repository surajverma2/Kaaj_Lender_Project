import { Routes, Route } from 'react-router-dom'
import AppLayout from '@/components/layout/AppLayout'
import Dashboard from '@/pages/Dashboard/Dashboard'
import ApplicationsList from '@/pages/Applications/ApplicationsList'
import NewApplication from '@/pages/Applications/NewApplication'
import ApplicationDetail from '@/pages/Applications/ApplicationDetail'
import MatchResults from '@/pages/Applications/MatchResults'
import LendersList from '@/pages/Lenders/LendersList'
import LenderDetail from '@/pages/Lenders/LenderDetail'

function App() {
    return (
        <Routes>
            <Route path="/" element={<AppLayout />}>
                <Route index element={<Dashboard />} />

                {/* Applications */}
                <Route path="applications" element={<ApplicationsList />} />
                <Route path="applications/new" element={<NewApplication />} />
                <Route path="applications/:id" element={<ApplicationDetail />} />
                <Route path="applications/:id/results" element={<MatchResults />} />

                {/* Lenders */}
                <Route path="lenders" element={<LendersList />} />
                <Route path="lenders/:id" element={<LenderDetail />} />
            </Route>
        </Routes>
    )
}

export default App
