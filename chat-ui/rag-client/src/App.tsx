import { useRef, useState } from 'react'
import type { FormEvent, KeyboardEvent } from 'react'
import './App.css'

type KnowledgeDocument = {
  external_id: string
  type: 'faq' | 'policy' | 'article'
  title: string
  content: string
  category: string | null
  tags: string[]
  language: string
  updated_at: string
}

type KnowledgePayload = {
  schema_version?: string
  tenant_id?: string
  documents: KnowledgeDocument[]
}

type Source = {
  id: string
  title: string | null
  external_id: string
  distance: number
}

type Message = {
  role: 'user' | 'assistant'
  content: string
  sources?: Source[]
}

type ChatResponse = {
  conversation_id: string
  answer: string
  sources: Source[]
}

const API_BASE = (import.meta.env.VITE_API_URL as string | undefined)?.replace(/\/$/, '') || 'http://localhost:8000'

async function apiRequest<T>(path: string, options?: RequestInit): Promise<T> {
  const response = await fetch(`${API_BASE}${path}`, {
    ...options,
    headers: {
      'Content-Type': 'application/json',
      ...options?.headers,
    },
  })

  if (!response.ok) {
    let detail = `Request failed (${response.status})`
    try {
      const body = await response.json()
      detail = body.detail?.[0]?.msg || body.detail || detail
    } catch {
      // Keep the HTTP status fallback.
    }
    throw new Error(detail)
  }

  return response.json() as Promise<T>
}

function normalizeDocuments(payload: KnowledgePayload | KnowledgeDocument[]): KnowledgeDocument[] {
  const rawDocuments = Array.isArray(payload) ? payload : payload.documents
  if (!Array.isArray(rawDocuments)) {
    throw new Error('The knowledge file must contain a documents array.')
  }

  return rawDocuments.map((document, index) => {
    if (!document.external_id || !document.title || !document.content) {
      throw new Error(`Document ${index + 1} needs external_id, title, and content.`)
    }
    if (!['faq', 'policy', 'article'].includes(document.type)) {
      throw new Error(`Document ${index + 1} has an unsupported type: ${document.type}`)
    }

    return {
      external_id: document.external_id,
      type: document.type,
      title: document.title,
      content: document.content,
      category: document.category || null,
      tags: Array.isArray(document.tags) ? document.tags : [],
      language: document.language || 'en',
      updated_at: document.updated_at || new Date().toISOString(),
    }
  })
}

function App() {
  const [tenantId, setTenantId] = useState('demo-tenant')
  const [messages, setMessages] = useState<Message[]>([])
  const [question, setQuestion] = useState('')
  const [conversationId, setConversationId] = useState<string | null>(null)
  const [documentCount, setDocumentCount] = useState<number | null>(null)
  const [chunkCount, setChunkCount] = useState<number | null>(null)
  const [selectedFile, setSelectedFile] = useState<File | null>(null)
  const [status, setStatus] = useState('No knowledge base loaded')
  const [isBusy, setIsBusy] = useState(false)
  const [isChatting, setIsChatting] = useState(false)
  const [error, setError] = useState('')
  const fileInputRef = useRef<HTMLInputElement>(null)
  const messageEndRef = useRef<HTMLDivElement>(null)

  const requireTenant = () => {
    const trimmedTenant = tenantId.trim()
    if (!trimmedTenant) {
      throw new Error('Enter a tenant ID before continuing.')
    }
    return trimmedTenant
  }

  const uploadDocuments = async (documents: KnowledgeDocument[]) => {
    const currentTenant = requireTenant()
    setIsBusy(true)
    setError('')

    try {
      setStatus(`Uploading ${documents.length} documents...`)
      const uploadResult = await apiRequest<{ document_count: number }>('/knowledge/upload', {
        method: 'POST',
        body: JSON.stringify({
          schema_version: '1.0',
          tenant_id: currentTenant,
          documents,
        }),
      })

      setStatus('Generating embeddings and indexing...')
      const processResult = await apiRequest<{ document_count: number; chunk_count: number }>(
        `/knowledge/process/${encodeURIComponent(currentTenant)}`,
        { method: 'POST' },
      )

      setDocumentCount(uploadResult.document_count)
      setChunkCount(processResult.chunk_count)
      setConversationId(null)
      setMessages([])
      setStatus(`Knowledge ready: ${uploadResult.document_count} documents, ${processResult.chunk_count} chunks`)
    } catch (requestError) {
      setError(requestError instanceof Error ? requestError.message : 'Knowledge processing failed.')
    } finally {
      setIsBusy(false)
    }
  }

  const handleFileUpload = async () => {
    if (!selectedFile) {
      setError('Choose a JSON knowledge-base file first.')
      return
    }

    try {
      const parsed = JSON.parse(await selectedFile.text()) as KnowledgePayload | KnowledgeDocument[]
      await uploadDocuments(normalizeDocuments(parsed))
    } catch (parseError) {
      setError(parseError instanceof Error ? parseError.message : 'Could not read the JSON file.')
    }
  }

  const loadBundledKnowledge = async () => {
    setIsBusy(true)
    setError('')

    try {
      const response = await fetch('/knowledgeBase.json')
      if (!response.ok) {
        throw new Error('Could not load the bundled knowledge base.')
      }
      const parsed = await response.json() as KnowledgePayload
      await uploadDocuments(normalizeDocuments(parsed))
    } catch (loadError) {
      setError(loadError instanceof Error ? loadError.message : 'Could not load knowledge.')
    } finally {
      setIsBusy(false)
    }
  }

  const resetConversation = () => {
    setConversationId(null)
    setMessages([])
  }

  const sendMessage = async (event: FormEvent) => {
    event.preventDefault()
    const trimmedQuestion = question.trim()
    if (!trimmedQuestion) return

    let currentTenant: string
    try {
      currentTenant = requireTenant()
    } catch (tenantError) {
      setError(tenantError instanceof Error ? tenantError.message : 'Enter a tenant ID.')
      return
    }

    setQuestion('')
    setError('')
    setIsChatting(true)
    setMessages((current) => [...current, { role: 'user', content: trimmedQuestion }])

    try {
      const result = await apiRequest<ChatResponse>('/chat', {
        method: 'POST',
        body: JSON.stringify({
          tenant_id: currentTenant,
          conversation_id: conversationId,
          message: trimmedQuestion,
        }),
      })

      setConversationId(result.conversation_id)
      setMessages((current) => [
        ...current,
        { role: 'assistant', content: result.answer, sources: result.sources },
      ])
      window.setTimeout(() => messageEndRef.current?.scrollIntoView({ behavior: 'smooth' }), 50)
    } catch (chatError) {
      setError(chatError instanceof Error ? chatError.message : 'The chat request failed.')
    } finally {
      setIsChatting(false)
    }
  }

  const handleComposerKeyDown = (event: KeyboardEvent<HTMLTextAreaElement>) => {
    if (event.key === 'Enter' && !event.shiftKey) {
      event.preventDefault()
      event.currentTarget.form?.requestSubmit()
    }
  }

  return (
    <main className="app-shell">
      <aside className="sidebar">
        <div>
          <div className="brand">
            <div className="brand-mark">R</div>
            <div>
              <strong>RAG Studio</strong>
              <span>Knowledge workspace</span>
            </div>
          </div>

          <label className="field-label" htmlFor="tenant-id">Tenant ID</label>
          <input
            id="tenant-id"
            className="tenant-input"
            value={tenantId}
            onChange={(event) => setTenantId(event.target.value)}
            placeholder="e.g. demo-tenant"
          />

          <div className="section-heading">
            <span>Knowledge base</span>
            {documentCount !== null && <span className="count-badge">{documentCount}</span>}
          </div>

          <button className="primary-button" type="button" onClick={loadBundledKnowledge} disabled={isBusy}>
            Load sample knowledge
          </button>

          <div className="sample-actions">
            <a href="/knowledgeBase.json" target="_blank" rel="noreferrer">
              View sample
            </a>
            <a href="/knowledgeBase.json" download="knowledgeBase.json">
              Download JSON
            </a>
          </div>

          <div className="divider"><span>or upload JSON</span></div>

          <input
            ref={fileInputRef}
            className="file-input"
            type="file"
            accept=".json,application/json"
            onChange={(event) => setSelectedFile(event.target.files?.[0] || null)}
          />
          <button
            className="secondary-button"
            type="button"
            onClick={handleFileUpload}
            disabled={isBusy || !selectedFile}
          >
            Upload &amp; process
          </button>
        </div>

        <div className="workspace-status">
          <div className={`status-dot ${chunkCount !== null ? 'ready' : ''}`} />
          <div>
            <strong>{chunkCount !== null ? 'Ready' : 'Setup needed'}</strong>
            <span>{status}</span>
            {chunkCount !== null && <span>{chunkCount} searchable chunks</span>}
          </div>
        </div>
      </aside>

      <section className="chat-panel">
        <header className="chat-header">
          <div>
            <span className="eyebrow">Tenant</span>
            <h1>{tenantId.trim() || 'Not selected'}</h1>
          </div>
          <button className="new-chat-button" type="button" onClick={resetConversation} disabled={messages.length === 0}>
            New chat
          </button>
        </header>

        <div className="messages">
          {messages.length === 0 ? (
            <div className="empty-state">
              <div className="empty-icon">AI</div>
              <h2>Ask about your knowledge base</h2>
              <p>Load or upload documents, then start a grounded conversation.</p>
              <div className="suggestions">
                {['How long does a refund take?', 'How can I track my order?', 'Can I cancel an order?'].map((suggestion) => (
                  <button type="button" key={suggestion} onClick={() => setQuestion(suggestion)}>
                    {suggestion}
                  </button>
                ))}
              </div>
            </div>
          ) : (
            messages.map((message, index) => (
              <article className={`message ${message.role}`} key={`${message.role}-${index}`}>
                <div className="avatar">{message.role === 'assistant' ? 'AI' : 'You'}</div>
                <div className="message-body">
                  <span className="message-author">{message.role === 'assistant' ? 'RAG Assistant' : 'You'}</span>
                  <p>{message.content}</p>
                  {message.sources && message.sources.length > 0 && (
                    <div className="sources">
                      <span>Sources</span>
                      {message.sources.map((source) => (
                        <div className="source-chip" key={source.id}>
                          <strong>{source.title || source.external_id}</strong>
                          <small>{source.external_id}</small>
                        </div>
                      ))}
                    </div>
                  )}
                </div>
              </article>
            ))
          )}
          {isChatting && (
            <article className="message assistant">
              <div className="avatar">AI</div>
              <div className="typing"><i /><i /><i /></div>
            </article>
          )}
          {error && <div className="error-banner">{error}</div>}
          <div ref={messageEndRef} />
        </div>

        <form className="composer" onSubmit={sendMessage}>
          <textarea
            value={question}
            onChange={(event) => setQuestion(event.target.value)}
            onKeyDown={handleComposerKeyDown}
            placeholder="Ask a question..."
            rows={1}
          />
          <button type="submit" disabled={isChatting || !question.trim()} aria-label="Send message">↑</button>
        </form>
      </section>
    </main>
  )
}

export default App
