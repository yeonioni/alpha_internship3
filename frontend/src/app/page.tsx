'use client';

import { useState, useEffect } from 'react';
import { 
  MagnifyingGlassIcon, 
  ArrowPathIcon,
  ChartBarIcon,
  DocumentTextIcon,
  LinkIcon,
  EyeIcon,
  CursorArrowRaysIcon,
  CheckCircleIcon,
  ExclamationTriangleIcon
} from '@heroicons/react/24/outline';
import { BarChart, Bar, XAxis, YAxis, CartesianGrid, Tooltip, Legend, ResponsiveContainer, LineChart, Line } from 'recharts';
import { format, parseISO } from 'date-fns';
import { ko } from 'date-fns/locale';


interface Campaign {
  id: string;
  campaign_name: string;
  impressions: number;
  clicks: number;
  date_start: string;
  date_stop: string;
  actions?: any[];
}

interface CampaignMapping {
  [key: string]: {
    ga_path: string;
    sheet_url: string;
  };
}

interface GAData {
  campaign_name: string;
  ga_path: string;
  sessions: number;
  impressions: number;
  eventCount: number;
}

interface CombinedData {
  campaign_name: string;
  impressions: number;
  clicks: number;
  sessions: number;
  eventCount: number;
  customer_engagement_rate: number;
  survey_response_rate: number;
}

export default function Dashboard() {
  const [campaignInput, setCampaignInput] = useState('');
  const [startDate, setStartDate] = useState('');
  const [endDate, setEndDate] = useState('');
  const [isSearching, setIsSearching] = useState(false);
  const [metaCampaigns, setMetaCampaigns] = useState<Campaign[]>([]);
  const [campaignMapping, setCampaignMapping] = useState<CampaignMapping>({});
  const [gaData, setGaData] = useState<GAData[]>([]);
  const [combinedData, setCombinedData] = useState<CombinedData[]>([]);
  const [currentStep, setCurrentStep] = useState<'input' | 'mapping' | 'analysis'>('input');
  const [error, setError] = useState('');
  const [isClient, setIsClient] = useState(false);

  // 클라이언트 사이드에서만 실행 - hydration 문제 방지
  useEffect(() => {
    // 약간의 지연을 두어 hydration 완료 후 실행
    const timer = setTimeout(() => {
      setIsClient(true);
      const today = new Date();
      const formattedDate = format(today, 'yyyy-MM-dd');
      setStartDate(formattedDate);
      setEndDate(formattedDate);
    }, 100);
    
    return () => clearTimeout(timer);
  }, []);

  // 초기화 함수
  const resetFilters = () => {
    setCampaignInput('');
    const today = new Date();
    const formattedDate = format(today, 'yyyy-MM-dd');
    setStartDate(formattedDate);
    setEndDate(formattedDate);
    setMetaCampaigns([]);
    setCampaignMapping({});
    setGaData([]);
    setCombinedData([]);
    setCurrentStep('input');
    setError('');
  };

  // 검색 함수
  const handleSearch = async () => {
    if (!campaignInput.trim()) {
      setError('캠페인명을 입력해주세요.');
      return;
    }

    setIsSearching(true);
    setError('');

    try {
      // 실제 메타 API 호출
      const response = await fetch(`http://localhost:8000/meta/campaigns?start_date=${startDate}&end_date=${endDate}`);
      
      if (!response.ok) {
        throw new Error('메타 API 호출 실패');
      }

      const result = await response.json();
      const campaigns = result.data || [];

      // 사용자가 입력한 캠페인명과 일치하는 캠페인만 필터링
      const filteredCampaigns = campaigns.filter((campaign: any) => 
        campaign.campaign_name.toLowerCase().includes(campaignInput.toLowerCase())
      );

      if (filteredCampaigns.length === 0) {
        setError('입력한 캠페인명과 일치하는 데이터가 없습니다.');
        return;
      }

      // Campaign 타입에 맞게 데이터 변환
      const metaCampaigns: Campaign[] = filteredCampaigns.map((campaign: any, index: number) => ({
        id: String(index + 1),
        campaign_name: campaign.campaign_name,
        impressions: campaign.impressions || 0,
        clicks: campaign.clicks || 0,
        date_start: startDate,
        date_stop: endDate,
      }));

      setMetaCampaigns(metaCampaigns);
      setCurrentStep('mapping');
    } catch (err) {
      setError('데이터 검색 중 오류가 발생했습니다.');
      console.error('Search error:', err);
    } finally {
      setIsSearching(false);
    }
  };

  // 매핑 정보 저장
  const handleMappingSubmit = () => {
    const campaignsWithGA = Object.entries(campaignMapping).filter(([_, mapping]) => mapping.ga_path);
    
    if (campaignsWithGA.length === 0) {
      setError('GA 경로를 입력한 캠페인이 없습니다.');
      return;
    }

    // GA 데이터 수집 (실제로는 API 호출)
    const mockGAData: GAData[] = campaignsWithGA.map(([campaignName, mapping]) => ({
      campaign_name: campaignName,
      ga_path: mapping.ga_path,
      sessions: Math.floor(Math.random() * 1000) + 100,
      impressions: Math.floor(Math.random() * 5000) + 500,
      eventCount: Math.floor(Math.random() * 100) + 10,
    }));

    setGaData(mockGAData);
    setCurrentStep('analysis');
    setError('');
  };

  // 데이터 조인 및 분석
  useEffect(() => {
    if (metaCampaigns.length > 0 && gaData.length > 0) {
      const combined = metaCampaigns.map(meta => {
        const ga = gaData.find(g => g.campaign_name === meta.campaign_name);
        if (ga) {
          return {
            campaign_name: meta.campaign_name,
            impressions: meta.impressions,
            clicks: meta.clicks,
            sessions: ga.sessions,
            eventCount: ga.eventCount,
            customer_engagement_rate: meta.impressions > 0 ? (ga.sessions / meta.impressions) * 100 : 0,
            survey_response_rate: meta.impressions > 0 ? (ga.eventCount / meta.impressions) * 100 : 0,
          };
        } else {
          return {
            campaign_name: meta.campaign_name,
            impressions: meta.impressions,
            clicks: meta.clicks,
            sessions: 0,
            eventCount: 0,
            customer_engagement_rate: 0,
            survey_response_rate: 0,
          };
        }
      });

      setCombinedData(combined);
    }
  }, [metaCampaigns, gaData]);

  // 클라이언트 사이드에서만 렌더링
  if (!isClient) {
    return (
      <div className="min-h-screen bg-gray-50 flex items-center justify-center">
        <div className="text-center">
          <div className="animate-spin rounded-full h-32 w-32 border-b-2 border-blue-600 mx-auto"></div>
          <p className="mt-4 text-gray-600">로딩 중...</p>
        </div>
      </div>
    );
  }

    return (
    <div className="min-h-screen bg-gray-50">
        {/* 헤더 */}
        <div className="bg-white shadow-sm border-b">
          <div className="max-w-7xl mx-auto px-4 sm:px-6 lg:px-8">
            <div className="flex justify-between items-center py-6">
              <div className="flex items-center">
                <ChartBarIcon className="h-8 w-8 text-blue-600 mr-3" />
                <h1 className="text-2xl font-bold text-gray-900">시장성 테스트 대시보드</h1>
              </div>
              <button
                onClick={resetFilters}
                className="inline-flex items-center px-4 py-2 border border-gray-300 rounded-md shadow-sm text-sm font-medium text-gray-700 bg-white hover:bg-gray-50 focus:outline-none focus:ring-2 focus:ring-offset-2 focus:ring-blue-500"
              >
                <ArrowPathIcon className="h-4 w-4 mr-2" />
                초기화
              </button>
            </div>
          </div>
        </div>

        <div className="max-w-7xl mx-auto px-4 sm:px-6 lg:px-8 py-8">
        {/* 진행 단계 표시 */}
        <div className="mb-8">
          <div className="flex items-center justify-center">
            <div className="flex items-center space-x-4">
              <div className={`flex items-center ${currentStep === 'input' ? 'text-blue-600' : 'text-gray-400'}`}>
                <div className={`w-8 h-8 rounded-full flex items-center justify-center border-2 ${currentStep === 'input' ? 'border-blue-600 bg-blue-600 text-white' : 'border-gray-300 bg-white'}`}>
                  1
                </div>
                <span className="ml-2 font-medium">입력</span>
              </div>
              <div className="w-16 h-0.5 bg-gray-300"></div>
              <div className={`flex items-center ${currentStep === 'mapping' ? 'text-blue-600' : 'text-gray-400'}`}>
                <div className={`w-8 h-8 rounded-full flex items-center justify-center border-2 ${currentStep === 'mapping' ? 'border-blue-600 bg-blue-600 text-white' : 'border-gray-300 bg-white'}`}>
                  2
                </div>
                <span className="ml-2 font-medium">매핑</span>
              </div>
              <div className="w-16 h-0.5 bg-gray-300"></div>
              <div className={`flex items-center ${currentStep === 'analysis' ? 'text-blue-600' : 'text-gray-400'}`}>
                <div className={`w-8 h-8 rounded-full flex items-center justify-center border-2 ${currentStep === 'analysis' ? 'border-blue-600 bg-blue-600 text-white' : 'border-gray-300 bg-white'}`}>
                  3
                </div>
                <span className="ml-2 font-medium">분석</span>
              </div>
            </div>
          </div>
        </div>

        {/* 1단계: 사용자 입력 */}
        {currentStep === 'input' && (
          <div className="bg-white rounded-lg shadow p-6 mb-8">
            <h2 className="text-lg font-semibold text-gray-900 mb-6 flex items-center">
              <DocumentTextIcon className="h-5 w-5 mr-2" />
              캠페인 정보 입력
            </h2>
            
            <div className="grid grid-cols-1 md:grid-cols-4 gap-4 mb-6">
              <div className="md:col-span-2">
                <label className="block text-sm font-medium text-gray-700 mb-2">
                  캠페인명
                </label>
                <input
                  type="text"
                  value={campaignInput}
                  onChange={(e) => setCampaignInput(e.target.value)}
                  placeholder="예: 이젠오토"
                  className="w-full px-3 py-2 border border-gray-300 rounded-md shadow-sm focus:outline-none focus:ring-blue-500 focus:border-blue-500"
                />
                <p className="mt-1 text-sm text-gray-500">
                  메타 API에서 실제 캠페인명을 검색합니다. 정확한 캠페인명을 입력해주세요.
                </p>
              </div>
              <div>
                <label className="block text-sm font-medium text-gray-700 mb-2">
                  시작 날짜
                </label>
                <input
                  type="date"
                  value={startDate}
                  onChange={(e) => setStartDate(e.target.value)}
                  className="w-full px-3 py-2 border border-gray-300 rounded-md shadow-sm focus:outline-none focus:ring-blue-500 focus:border-blue-500"
                />
              </div>
              <div>
                <label className="block text-sm font-medium text-gray-700 mb-2">
                  종료 날짜
                </label>
                <input
                  type="date"
                  value={endDate}
                  onChange={(e) => setEndDate(e.target.value)}
                  className="w-full px-3 py-2 border border-gray-300 rounded-md shadow-sm focus:outline-none focus:ring-blue-500 focus:border-blue-500"
                />
              </div>
            </div>

            <button
              onClick={handleSearch}
              disabled={isSearching}
              className="w-full md:w-auto px-6 py-3 bg-blue-600 text-white font-medium rounded-md hover:bg-blue-700 focus:outline-none focus:ring-2 focus:ring-offset-2 focus:ring-blue-500 disabled:opacity-50 disabled:cursor-not-allowed flex items-center justify-center"
            >
              {isSearching ? (
                <>
                  <ArrowPathIcon className="h-4 w-4 mr-2 animate-spin" />
                  검색 중...
                </>
              ) : (
                <>
                  <MagnifyingGlassIcon className="h-4 w-4 mr-2" />
                  검색
                </>
              )}
            </button>
          </div>
        )}

        {/* 2단계: GA 경로 및 구글시트 입력 */}
        {currentStep === 'mapping' && (
          <div className="bg-white rounded-lg shadow p-6 mb-8">
            <h2 className="text-lg font-semibold text-gray-900 mb-6 flex items-center">
              <LinkIcon className="h-5 w-5 mr-2" />
              GA 경로 및 구글시트 매핑
            </h2>

            <div className="mb-4 p-4 bg-blue-50 rounded-lg">
              <p className="text-blue-800 text-sm">
                <strong>찾은 캠페인:</strong> {metaCampaigns.length}개
              </p>
              <p className="text-blue-800 text-sm mt-1">
                <strong>주의:</strong> GA 경로를 입력하지 않으면 해당 데이터는 사용되지 않습니다.
              </p>
            </div>

            <div className="space-y-4 mb-6">
              {metaCampaigns.map((campaign, index) => (
                <div key={campaign.id} className="border border-gray-200 rounded-lg p-4">
                  <h3 className="font-medium text-gray-900 mb-3">
                    {index + 1}. {campaign.campaign_name}
                  </h3>
                  <div className="grid grid-cols-1 md:grid-cols-2 gap-4">
                    <div>
                      <label className="block text-sm font-medium text-gray-700 mb-2">
                        GA 경로
                      </label>
                      <input
                        type="text"
                        placeholder="/123"
                        value={campaignMapping[campaign.campaign_name]?.ga_path || ''}
                        onChange={(e) => setCampaignMapping(prev => ({
                          ...prev,
                          [campaign.campaign_name]: {
                            ...prev[campaign.campaign_name],
                            ga_path: e.target.value
                          }
                        }))}
                        className="w-full px-3 py-2 border border-gray-300 rounded-md shadow-sm focus:outline-none focus:ring-blue-500 focus:border-blue-500"
                      />
                    </div>
                    <div>
                      <label className="block text-sm font-medium text-gray-700 mb-2">
                        구글시트 URL
                      </label>
                      <input
                        type="url"
                        placeholder="https://docs.google.com/spreadsheets/..."
                        value={campaignMapping[campaign.campaign_name]?.sheet_url || ''}
                        onChange={(e) => setCampaignMapping(prev => ({
                          ...prev,
                          [campaign.campaign_name]: {
                            ...prev[campaign.campaign_name],
                            sheet_url: e.target.value
                          }
                        }))}
                        className="w-full px-3 py-2 border border-gray-300 rounded-md shadow-sm focus:outline-none focus:ring-blue-500 focus:border-blue-500"
                      />
                    </div>
                  </div>
                </div>
              ))}
            </div>

            {/* 매핑 상태 표시 */}
            <div className="mb-6">
              <h4 className="font-medium text-gray-900 mb-3">현재 매핑 상태</h4>
              <div className="overflow-x-auto">
                <table className="min-w-full divide-y divide-gray-200">
                  <thead className="bg-gray-50">
                    <tr>
                      <th className="px-6 py-3 text-left text-xs font-medium text-gray-500 uppercase tracking-wider">캠페인명</th>
                      <th className="px-6 py-3 text-left text-xs font-medium text-gray-500 uppercase tracking-wider">GA 경로</th>
                      <th className="px-6 py-3 text-left text-xs font-medium text-gray-500 uppercase tracking-wider">구글시트</th>
                      <th className="px-6 py-3 text-left text-xs font-medium text-gray-500 uppercase tracking-wider">GA 데이터 사용</th>
                    </tr>
                  </thead>
                  <tbody className="bg-white divide-y divide-gray-200">
                    {metaCampaigns.map((campaign) => {
                      const mapping = campaignMapping[campaign.campaign_name];
                      const hasGAPath = mapping?.ga_path;
                      return (
                        <tr key={campaign.id}>
                          <td className="px-6 py-4 whitespace-nowrap text-sm font-medium text-gray-900">
                            {campaign.campaign_name}
                          </td>
                          <td className="px-6 py-4 whitespace-nowrap text-sm text-gray-500">
                            {mapping?.ga_path || '미입력'}
                          </td>
                          <td className="px-6 py-4 whitespace-nowrap text-sm text-gray-500">
                            {mapping?.sheet_url || '미입력'}
                          </td>
                          <td className="px-6 py-4 whitespace-nowrap">
                            {hasGAPath ? (
                              <span className="inline-flex items-center px-2.5 py-0.5 rounded-full text-xs font-medium bg-green-100 text-green-800">
                                <CheckCircleIcon className="h-4 w-4 mr-1" />
                                사용
                              </span>
                            ) : (
                              <span className="inline-flex items-center px-2.5 py-0.5 rounded-full text-xs font-medium bg-red-100 text-red-800">
                                <ExclamationTriangleIcon className="h-4 w-4 mr-1" />
                                미사용
                              </span>
                            )}
                          </td>
                        </tr>
                      );
                    })}
                  </tbody>
                </table>
              </div>
            </div>

            <button
              onClick={handleMappingSubmit}
              className="w-full md:w-auto px-6 py-3 bg-green-600 text-white font-medium rounded-md hover:bg-green-700 focus:outline-none focus:ring-2 focus:ring-offset-2 focus:ring-green-500"
            >
              매핑 정보 저장 및 분석 시작
            </button>
          </div>
        )}

        {/* 3단계: 데이터 분석 및 대시보드 */}
        {currentStep === 'analysis' && (
          <div className="space-y-8">
            {/* 데이터 수집 상태 */}
            <div className="bg-white rounded-lg shadow p-6">
              <h2 className="text-lg font-semibold text-gray-900 mb-6 flex items-center">
                <ChartBarIcon className="h-5 w-5 mr-2" />
                데이터 수집 및 분석
              </h2>
              
              <div className="grid grid-cols-1 md:grid-cols-3 gap-4 mb-6">
                <div className="bg-blue-50 p-4 rounded-lg">
                  <div className="flex items-center">
                    <EyeIcon className="h-8 w-8 text-blue-600 mr-3" />
                    <div>
                      <p className="text-sm font-medium text-blue-600">메타 데이터</p>
                      <p className="text-2xl font-bold text-blue-900">{metaCampaigns.length}개</p>
                    </div>
                  </div>
                </div>
                <div className="bg-green-50 p-4 rounded-lg">
                  <div className="flex items-center">
                    <CursorArrowRaysIcon className="h-8 w-8 text-green-600 mr-3" />
                    <div>
                      <p className="text-sm font-medium text-green-600">GA 데이터</p>
                      <p className="text-2xl font-bold text-green-900">{gaData.length}개</p>
                    </div>
                  </div>
                </div>
                <div className="bg-purple-50 p-4 rounded-lg">
                  <div className="flex items-center">
                    <ChartBarIcon className="h-8 w-8 text-purple-600 mr-3" />
                    <div>
                      <p className="text-sm font-medium text-purple-600">통합 데이터</p>
                      <p className="text-2xl font-bold text-purple-900">{combinedData.length}개</p>
                    </div>
                  </div>
                </div>
              </div>
            </div>

            {/* 성과 지표 테이블 */}
            <div className="bg-white rounded-lg shadow p-6">
              <h3 className="text-lg font-semibold text-gray-900 mb-6">캠페인별 성과 지표</h3>
              <div className="overflow-x-auto">
                <table className="min-w-full divide-y divide-gray-200">
                  <thead className="bg-gray-50">
                    <tr>
                      <th className="px-6 py-3 text-left text-xs font-medium text-gray-500 uppercase tracking-wider">캠페인명</th>
                      <th className="px-6 py-3 text-left text-xs font-medium text-gray-500 uppercase tracking-wider">노출수</th>
                      <th className="px-6 py-3 text-left text-xs font-medium text-gray-500 uppercase tracking-wider">클릭수</th>
                      <th className="px-6 py-3 text-left text-xs font-medium text-gray-500 uppercase tracking-wider">GA 세션수</th>
                      <th className="px-6 py-3 text-left text-xs font-medium text-gray-500 uppercase tracking-wider">GA 이벤트수</th>
                      <th className="px-6 py-3 text-left text-xs font-medium text-gray-500 uppercase tracking-wider">고객유입율(%)</th>
                      <th className="px-6 py-3 text-left text-xs font-medium text-gray-500 uppercase tracking-wider">설문응답율(%)</th>
                    </tr>
                  </thead>
                  <tbody className="bg-white divide-y divide-gray-200">
                    {combinedData.map((data, index) => (
                      <tr key={index}>
                        <td className="px-6 py-4 whitespace-nowrap text-sm font-medium text-gray-900">
                          {data.campaign_name}
                        </td>
                        <td className="px-6 py-4 whitespace-nowrap text-sm text-gray-500">
                          {data.impressions.toLocaleString()}
                        </td>
                        <td className="px-6 py-4 whitespace-nowrap text-sm text-gray-500">
                          {data.clicks.toLocaleString()}
                        </td>
                        <td className="px-6 py-4 whitespace-nowrap text-sm text-gray-500">
                          {data.sessions.toLocaleString()}
                        </td>
                        <td className="px-6 py-4 whitespace-nowrap text-sm text-gray-500">
                          {data.eventCount.toLocaleString()}
                        </td>
                        <td className="px-6 py-4 whitespace-nowrap text-sm text-gray-500">
                          {data.customer_engagement_rate.toFixed(2)}%
                        </td>
                        <td className="px-6 py-4 whitespace-nowrap text-sm text-gray-500">
                          {data.survey_response_rate.toFixed(2)}%
                        </td>
                      </tr>
                    ))}
                  </tbody>
                </table>
              </div>
            </div>

            {/* 차트 */}
            <div className="grid grid-cols-1 lg:grid-cols-2 gap-8">
              {/* 노출수 vs 클릭수 차트 */}
              <div className="bg-white rounded-lg shadow p-6">
                <h3 className="text-lg font-semibold text-gray-900 mb-6">노출수 vs 클릭수</h3>
                <ResponsiveContainer width="100%" height={300}>
                  <BarChart data={combinedData}>
                    <CartesianGrid strokeDasharray="3 3" />
                    <XAxis dataKey="campaign_name" />
                    <YAxis />
                    <Tooltip />
                    <Legend />
                    <Bar dataKey="impressions" fill="#3B82F6" name="노출수" />
                    <Bar dataKey="clicks" fill="#10B981" name="클릭수" />
                  </BarChart>
                </ResponsiveContainer>
              </div>

              {/* 고객유입율 차트 */}
              <div className="bg-white rounded-lg shadow p-6">
                <h3 className="text-lg font-semibold text-gray-900 mb-6">고객유입율</h3>
                <ResponsiveContainer width="100%" height={300}>
                  <BarChart data={combinedData}>
                    <CartesianGrid strokeDasharray="3 3" />
                    <XAxis dataKey="campaign_name" />
                    <YAxis />
                    <Tooltip />
                    <Legend />
                    <Bar dataKey="customer_engagement_rate" fill="#8B5CF6" name="고객유입율(%)" />
                  </BarChart>
                </ResponsiveContainer>
              </div>
            </div>
          </div>
        )}

        {/* 에러 메시지 */}
        {error && (
          <div className="bg-red-50 border border-red-200 rounded-md p-4 mb-6">
            <div className="flex">
              <ExclamationTriangleIcon className="h-5 w-5 text-red-400 mr-2" />
              <p className="text-sm text-red-800">{error}</p>
            </div>
          </div>
        )}
      </div>
    </div>
  );
}
