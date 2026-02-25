import { useQuery } from "@tenstack/react-query"
import axios from "axios"


//Base Api Hook
export default function useBaseApiHook(tablename, symbol, url) {
    return useQuery({
        queryKey: [tablename, symbol],
        queryFn: async () => {
            const res = await axios.get(url)
            return res.data
        },
    staleTime: 1000 * 60 * 5, // 5 minutes: fresh data
    cacheTime: 1000 * 60 * 30, // 30 minutes: keep in memory
    enable: isAuthenticated, // avoid unauth access
    refetchOnWindowFocus: false // optional: avoid too frequent calls
})}


//Mutual Funds
function useMFsPerformance(symbol) {
    const tablename = "MFsPerformance"
    const url = "/api/get_mfs_performance%symbol=${symbol}"
    
    useBaseApiHook(tablename, symbol, url)
}

function useMFsRisk(symbol) {
    const tablename = "MFsRisk"
    const url = "/api/get_mfs_risk%symbol=${symbol}"
    
    useBaseApiHook(tablename, symbol, url)
}

function useMFsRatings(symbol) {
    const tablename = "MFsRatings"
    const url = "/api/get_mfs_ratings%symbol=${symbol}"
    
    useBaseApiHook(tablename, symbol, url)
}

function useMFsComposition(symbol) {
    const tablename = "MFsComposition"
    const url = "/api/get_mfs_composition%symbol=${symbol}"
    
    useBaseApiHook(tablename, symbol, url)
}

function useMFsPurchaseInfo(symbol) {
    const tablename = "MFsPurchaseInfo"
    const url = "/api/get_mfs_purchase_info%symbol=${symbol}"
    
    useBaseApiHook(tablename, symbol, url)
}

function useMFsSustainability(symbol) {
    const tablename = "MFsSustainability"
    const url = "/api/get_mfs_sustainability%symbol=${symbol}"
    
    useBaseApiHook(tablename, symbol, url)
}

function useMFsAllData(symbol) {
    const tablename = "MFsAllData"
    const url = "/api/get_mfs_all_data%symbol=${symbol}"
    
    useBaseApiHook(tablename, symbol, url)
}



//ETFs
function useETFsPerformance(symbol) {
    const tablename = "ETFsPeroformance"
    const url = "/api/get_etfs_performance%symbol=${symbol}"
    
    useBaseApiHook(tablename, symbol, url)
}

function useETFsRisk(symbol) {
    const tablename = "ETFsRisk"
    const url = "/api/get_etfs_risk%symbol=${symbol}"
    
    useBaseApiHook(tablename, symbol, url)
}

function useETFsComposition(symbol) {
    const tablename = "ETFsComposition"
    const url = "/api/get_etfs_composition%symbol=${symbol}"
    
    useBaseApiHook(tablename, symbol, url)
}

function useETFsAllData(symbol) {
    const tablename = "ETFsAllData"
    const url = "/api/get_etfs_all_data%symbol=${symbol}"
    
    useBaseApiHook(tablename, symbol, url)
}



//Fundamentals
function useDividends(symbol) {
    const tablename = "Dividends"
    const url = "/api/get_dividends%symbol=${symbol}"
    
    useBaseApiHook(tablename, symbol, url)
}

function useEarnings(symbol) {
    const tablename = "Earnings"
    const url = "/api/get_earnings%symbol=${symbol}"
    
    useBaseApiHook(tablename, symbol, url)
}

function useIPOCalendar(symbol) {
    const tablename = "IPOCalendar"
    const url = "/api/get_ipo_calendar%symbol=${symbol}"
    
    useBaseApiHook(tablename, symbol, url)
}

function useStatistics(symbol) {
    const tablename = "Statistics"
    const url = "/api/get_statistics%symbol=${symbol}"
    
    useBaseApiHook(tablename, symbol, url)
}

function useIncomeStatement(symbol) {
    const tablename = "IncomeStatement"
    const url = "/api/get_income_statement%symbol=${symbol}"
    
    useBaseApiHook(tablename, symbol, url)
}

function useIncomeStatementConsolidated(symbol) {
    const tablename = "IncomeStatementConsolidated"
    const url = "/api/get_income_statement_consolidated%symbol=${symbol}"
    
    useBaseApiHook(tablename, symbol, url)
}

function useBalanceSheet(symbol) {
    const tablename = "BalanceSheet"
    const url = "/api/get_balance_sheet%symbol=${symbol}"
    
    useBaseApiHook(tablename, symbol, url)
}

function useBalanceSheetConsolidated(symbol) {
    const tablename = "BalanceSheetConsolidated"
    const url = "/api/get_balance_sheet_consolidated%symbol=${symbol}"
    
    useBaseApiHook(tablename, symbol, url)
}

function useCashFlow(symbol) {
    const tablename = "CashFlow"
    const url = "/api/get_cash_flow%symbol=${symbol}"
    
    useBaseApiHook(tablename, symbol, url)
}

function useCashFlowConsolidated(symbol) {
    const tablename = "CashFlowConsolidated"
    const url = "/api/get_cash_flow_consolidated%symbol=${symbol}"
    
    useBaseApiHook(tablename, symbol, url)
}



//Analysis
function useEarningsEstimate(symbol) {
    const tablename = "EarningsEstimate"
    const url = "/api/get_earnings_estimate%symbol=${symbol}"
    
    useBaseApiHook(tablename, symbol, url)
}

function useRevenueEstimate(symbol) {
    const tablename = "RevenueEstimate"
    const url = "/api/get_revenue_estimate%symbol=${symbol}"
    
    useBaseApiHook(tablename, symbol, url)
}

function useEPSTrend(symbol) {
    const tablename = "EPSTrend"
    const url = "/api/get_eps_trend%symbol=${symbol}"
    
    useBaseApiHook(tablename, symbol, url)
}

function useEPSRevisions(symbol) {
    const tablename = "EPSRevisions"
    const url = "/api/get_eps_revisions%symbol=${symbol}"
    
    useBaseApiHook(tablename, symbol, url)
}

function useGrowthEstimates(symbol) {
    const tablename = "GrowthEstimates"
    const url = "/api/get_growth_estimates%symbol=${symbol}"
    
    useBaseApiHook(tablename, symbol, url)
}

function useRecommendations(symbol) {
    const tablename = "Recommendations"
    const url = "/api/get_recommendations%symbol=${symbol}"
    
    useBaseApiHook(tablename, symbol, url)
}

function usePriceTarget(symbol) {
    const tablename = "PriceTarget"
    const url = "/api/get_price_target%symbol=${symbol}"
    
    useBaseApiHook(tablename, symbol, url)
}

function useAnalystRatingsLight(symbol) {
    const tablename = "AnalystRatingsLight"
    const url = "/api/get_analyst_ratings_light%symbol=${symbol}"
    
    useBaseApiHook(tablename, symbol, url)
}

function useAnalystRatingsUS(symbol) {
    const tablename = "AnalystRatingsUS"
    const url = "/api/get_analyst_ratings_us%symbol=${symbol}"
    
    useBaseApiHook(tablename, symbol, url)
}



//Regualtory
function useEdgarFillingsArchive(symbol) {
    const tablename = "EdgarFillingsArchive"
    const url = "/api/get_edgar_fillings_archive_%symbol=${symbol}"
    
    useBaseApiHook(tablename, symbol, url)
}

function useInsiderTransactions(symbol) {
    const tablename = "InsiderTransactions"
    const url = "/api/get_insider_transactions%symbol=${symbol}"
    
    useBaseApiHook(tablename, symbol, url)
}

function useInstitutionalHolders(symbol) {
    const tablename = "InstitutionalHolders"
    const url = "/api/get_institutional_holders%symbol=${symbol}"
    
    useBaseApiHook(tablename, symbol, url)
}

function useFundHolders(symbol) {
    const tablename = "FundHolders"
    const url = "/api/get_fund_holders%symbol=${symbol}"
    
    useBaseApiHook(tablename, symbol, url)
}
