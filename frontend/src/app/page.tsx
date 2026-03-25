"""
Next.js App Router - Main Page
"""
import { useState } from 'react'
import axios from 'axios'
import {
  RadarChart,
  PolarGrid,
  PolarAngleAxis,
  PolarRadiusAxis,
  Radar,
  ResponsiveContainer
} from 'recharts'

const API_BASE = 'http://localhost:8000'

interface ChildState {
  self_esteem: number
  security: number
  self_drive: number
  rebellion: number
  communication: number
  academic: number
  social: number
  emotional: number
}

interface DialogueMessage {
  speaker: string
  content: string
}

interface Impact {
  attribute: string
  change: number
  reason: string
}

export default function Home() {
  const [step, setStep] = useState<'setup' | 'simulation'>('setup')
  const [familyId, setFamilyId] = useState<string | null>(null)
  const [childState, setChildState] = useState<ChildState | null>(null)
  const [dialogue, setDialogue] = useState<DialogueMessage[]>([])
  const [impacts, setImpacts] = useState<Impact[]>([])
  const [loading, setLoading] = useState(false)
  const [eventTitle, setEventTitle] = useState('')

  const [form, setForm] = useState({
    name: '我的家庭',
    fatherName: '爸爸',
    motherName: '妈妈',
    childName: '宝宝',
    childAge: 5,
    parentingStyle: 'authoritative'
  })

  const createFamily = async () => {
    setLoading(true)
    try {
      const res = await axios.post(`${API_BASE}/families`, {
        name: form.name,
        father_name: form.fatherName,
        mother_name: form.motherName,
        child_name: form.childName,
        child_age: form.childAge,
        parenting_style: form.parentingStyle
      })
      setFamilyId(res.data.id)
      setChildState(res.data.child_state)
      setStep('simulation')
    } catch (e) {
      console.error(e)
    }
    setLoading(false)
  }

  const runSimulation = async (action: string) => {
    if (!familyId) return
    setLoading(true)
    try {
      const res = await axios.post(`${API_BASE}/simulation/run`, {
        family_id: familyId,
        event: eventTitle || undefined,
        parent_role: 'father',
        parent_action: action
      })
      setDialogue(res.data.dialogue)
      setImpacts(res.data.evaluation.impacts)
      setChildState(res.data.child_state)
      setEventTitle(res.data.event.title)
    } catch (e) {
      console.error(e)
    }
    setLoading(false)
  }

  const radarData = childState ? [
    { subject: '自尊心', value: childState.self_esteem, fullMark: 100 },
    { subject: '安全感', value: childState.security, fullMark: 100 },
    { subject: '自驱力', value: childState.self_drive, fullMark: 100 },
    { subject: '叛逆度', value: childState.rebellion, fullMark: 100 },
    { subject: '沟通意愿', value: childState.communication, fullMark: 100 },
    { subject: '学业表现', value: childState.academic, fullMark: 100 },
    { subject: '社交能力', value: childState.social, fullMark: 100 },
    { subject: '情绪调节', value: childState.emotional, fullMark: 100 },
  ] : []

  return (
    <div className="min-h-screen bg-gradient-to-br from-primary-50 to-secondary-50 p-8">
      <div className="max-w-6xl mx-auto">
        <header className="text-center mb-12">
          <h1 className="text-4xl font-bold text-gray-800 mb-2">
            赛博养娃 - Family Simulation AI
          </h1>
          <p className="text-gray-600">在数字沙盘中预演孩子的成长轨迹</p>
        </header>

        {step === 'setup' ? (
          <div className="max-w-md mx-auto bg-white rounded-2xl shadow-xl p-8">
            <h2 className="text-2xl font-semibold mb-6">创建您的家庭</h2>
            <div className="space-y-4">
              <input
                type="text"
                placeholder="家庭名称"
                value={form.name}
                onChange={e => setForm({...form, name: e.target.value})}
                className="w-full px-4 py-2 border rounded-lg"
              />
              <div className="grid grid-cols-2 gap-4">
                <input
                  type="text"
                  placeholder="爸爸名字"
                  value={form.fatherName}
                  onChange={e => setForm({...form, fatherName: e.target.value})}
                  className="px-4 py-2 border rounded-lg"
                />
                <input
                  type="text"
                  placeholder="妈妈名字"
                  value={form.motherName}
                  onChange={e => setForm({...form, motherName: e.target.value})}
                  className="px-4 py-2 border rounded-lg"
                />
              </div>
              <div className="grid grid-cols-2 gap-4">
                <input
                  type="text"
                  placeholder="孩子名字"
                  value={form.childName}
                  onChange={e => setForm({...form, childName: e.target.value})}
                  className="px-4 py-2 border rounded-lg"
                />
                <input
                  type="number"
                  placeholder="孩子年龄"
                  value={form.childAge}
                  onChange={e => setForm({...form, childAge: parseInt(e.target.value)})}
                  className="px-4 py-2 border rounded-lg"
                />
              </div>
              <button
                onClick={createFamily}
                disabled={loading}
                className="w-full py-3 bg-primary-600 text-white rounded-lg hover:bg-primary-700"
              >
                {loading ? '创建中...' : '开始模拟'}
              </button>
            </div>
          </div>
        ) : (
          <div className="grid grid-cols-1 lg:grid-cols-2 gap-8">
            <div className="space-y-6">
              <div className="bg-white rounded-2xl shadow-xl p-6">
                <h3 className="text-lg font-semibold mb-4">孩子成长状态</h3>
                <div className="h-80">
                  <ResponsiveContainer width="100%" height="100%">
                    <RadarChart data={radarData}>
                      <PolarGrid />
                      <PolarAngleAxis dataKey="subject" />
                      <PolarRadiusAxis angle={30} domain={[0, 100]} />
                      <Radar name="状态值" dataKey="value" stroke="#0ea5e9" fill="#0ea5e9" fillOpacity={0.6} />
                    </RadarChart>
                  </ResponsiveContainer>
                </div>
              </div>
              <div className="bg-white rounded-2xl shadow-xl p-6">
                <h3 className="text-lg font-semibold mb-4">模拟操作</h3>
                <div className="space-y-3">
                  <button onClick={() => runSimulation('和孩子好好谈谈')} className="w-full py-2 bg-green-100 text-green-700 rounded-lg">温和沟通</button>
                  <button onClick={() => runSimulation('严厉批评')} className="w-full py-2 bg-red-100 text-red-700 rounded-lg">严厉批评</button>
                  <button onClick={() => runSimulation('拥抱孩子')} className="w-full py-2 bg-purple-100 text-purple-700 rounded-lg">表达关爱</button>
                </div>
              </div>
            </div>
            <div className="bg-white rounded-2xl shadow-xl p-6">
              <h3 className="text-lg font-semibold mb-4">模拟对话 {eventTitle && `- ${eventTitle}`}</h3>
              <div className="space-y-4 h-96 overflow-y-auto mb-4">
                {dialogue.map((msg, i) => (
                  <div key={i} className={`p-3 rounded-lg ${msg.speaker === 'father' ? 'bg-blue-50 ml-8' : msg.speaker === 'child' ? 'bg-green-50 mr-8' : 'bg-gray-50'}`}>
                    <span className="text-xs text-gray-500">{msg.speaker}</span>
                    <p>{msg.content}</p>
                  </div>
                ))}
              </div>
              {impacts.length > 0 && (
                <div className="flex flex-wrap gap-2">
                  {impacts.map((impact, i) => (
                    <span key={i} className={`px-2 py-1 rounded text-sm ${impact.change > 0 ? 'bg-green-100' : 'bg-red-100'}`}>
                      {impact.attribute}: {impact.change > 0 ? '+' : ''}{impact.change}
                    </span>
                  ))}
                </div>
              )}
            </div>
          </div>
        )}
      </div>
    </div>
  )
}
