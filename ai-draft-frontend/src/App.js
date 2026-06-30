import { useEffect, useMemo, useState } from 'react';
import './App.css';

const API_BASE_URL = process.env.REACT_APP_API_BASE_URL || '';

const STATUS_LABELS = {
  WAITING: '대기',
  DRAFTED: '초안 생성',
  ANSWERED: '답변 완료',
};

async function request(path, options = {}) {
  const response = await fetch(`${API_BASE_URL}${path}`, {
    headers: {
      'Content-Type': 'application/json',
      ...options.headers,
    },
    ...options,
  });

  if (!response.ok) {
    const message = await response.text();
    throw new Error(message || `요청 실패 (${response.status})`);
  }

  return response.json();
}

function formatDate(value) {
  return new Intl.DateTimeFormat('ko-KR', {
    month: 'short',
    day: 'numeric',
    hour: '2-digit',
    minute: '2-digit',
  }).format(new Date(value));
}

function App() {
  const initialRole = window.location.pathname.startsWith('/admin') ? 'admin' : 'asker';
  const [role, setRole] = useState(initialRole);

  function switchRole(nextRole) {
    setRole(nextRole);
    window.history.pushState(null, '', nextRole === 'admin' ? '/admin' : '/ask');
  }

  return (
    <main className="app-shell">
      <nav className="role-nav" aria-label="사용자 역할">
        <div>
          <p className="eyebrow">AI Draft</p>
          <strong>{role === 'admin' ? '답변자 콘솔' : '문의 등록'}</strong>
        </div>
        <div className="role-tabs">
          <button
            className={role === 'asker' ? 'active' : ''}
            type="button"
            onClick={() => switchRole('asker')}
          >
            문의 등록자
          </button>
          <button
            className={role === 'admin' ? 'active' : ''}
            type="button"
            onClick={() => switchRole('admin')}
          >
            답변자
          </button>
        </div>
      </nav>

      {role === 'admin' ? <AdminWorkspace /> : <AskerWorkspace />}
    </main>
  );
}

function AskerWorkspace() {
  const [form, setForm] = useState({ title: '', content: '', author: '' });
  const [createdInquiry, setCreatedInquiry] = useState(null);
  const [lookupId, setLookupId] = useState('');
  const [lookupResult, setLookupResult] = useState(null);
  const [loading, setLoading] = useState({});
  const [error, setError] = useState('');

  async function createInquiry(event) {
    event.preventDefault();

    if (!form.title.trim() || !form.content.trim()) {
      setError('제목과 문의 내용을 입력해 주세요.');
      return;
    }

    setError('');
    setLoading((current) => ({ ...current, create: true }));

    try {
      const created = await request('/public/inquiries', {
        method: 'POST',
        body: JSON.stringify({
          title: form.title.trim(),
          content: form.content.trim(),
          author: form.author.trim() || null,
        }),
      });

      setCreatedInquiry(created);
      setLookupResult(created);
      setLookupId(String(created.inquiryId));
      setForm({ title: '', content: '', author: '' });
    } catch (err) {
      setError(`문의 등록에 실패했습니다. ${err.message}`);
    } finally {
      setLoading((current) => ({ ...current, create: false }));
    }
  }

  async function lookupInquiry(event) {
    event.preventDefault();

    if (!lookupId.trim()) {
      setError('조회할 문의 번호를 입력해 주세요.');
      return;
    }

    setError('');
    setLoading((current) => ({ ...current, lookup: true }));

    try {
      const inquiry = await request(`/public/inquiries/${lookupId.trim()}`);
      setLookupResult(inquiry);
    } catch (err) {
      setError(`문의 조회에 실패했습니다. ${err.message}`);
    } finally {
      setLoading((current) => ({ ...current, lookup: false }));
    }
  }

  return (
    <section className="public-layout">
      <section className="submit-panel">
        <div className="section-header">
          <p className="eyebrow">Question</p>
          <h1>문의 등록</h1>
        </div>

        {error && <div className="alert">{error}</div>}

        <form className="inquiry-form" onSubmit={createInquiry}>
          <label>
            작성자
            <input
              value={form.author}
              onChange={(event) => setForm({ ...form, author: event.target.value })}
              placeholder="선택 입력"
            />
          </label>
          <label>
            제목
            <input
              value={form.title}
              onChange={(event) => setForm({ ...form, title: event.target.value })}
              placeholder="문의 제목"
            />
          </label>
          <label>
            문의 내용
            <textarea
              value={form.content}
              onChange={(event) => setForm({ ...form, content: event.target.value })}
              placeholder="확인이 필요한 내용을 입력하세요."
              rows={8}
            />
          </label>
          <button className="primary-button" type="submit" disabled={loading.create}>
            {loading.create ? '등록 중...' : '문의 등록'}
          </button>
        </form>

        {createdInquiry && (
          <div className="success-box">
            <strong>문의가 등록되었습니다.</strong>
            <span>문의 번호 #{createdInquiry.inquiryId}</span>
          </div>
        )}
      </section>

      <section className="lookup-panel">
        <div className="section-header">
          <p className="eyebrow">Status</p>
          <h2>내 문의 조회</h2>
        </div>
        <form className="lookup-form" onSubmit={lookupInquiry}>
          <label>
            문의 번호
            <input
              value={lookupId}
              onChange={(event) => setLookupId(event.target.value)}
              placeholder="예: 1001"
            />
          </label>
          <button className="secondary-button" type="submit" disabled={loading.lookup}>
            {loading.lookup ? '조회 중...' : '조회'}
          </button>
        </form>

        {lookupResult ? (
          <InquiryStatusPanel inquiry={lookupResult} />
        ) : (
          <p className="empty-state">문의 번호로 처리 상태와 최종 답변을 확인할 수 있습니다.</p>
        )}
      </section>
    </section>
  );
}

function InquiryStatusPanel({ inquiry }) {
  return (
    <article className="question-box">
      <span className={`status ${inquiry.status.toLowerCase()}`}>
        {STATUS_LABELS[inquiry.status] || inquiry.status}
      </span>
      <h3>{inquiry.title}</h3>
      <p>{inquiry.content}</p>
      {inquiry.finalAnswer && (
        <div className="final-answer">
          <strong>답변</strong>
          <p>{inquiry.finalAnswer}</p>
        </div>
      )}
    </article>
  );
}

function AdminWorkspace() {
  const [inquiries, setInquiries] = useState([]);
  const [selectedId, setSelectedId] = useState(null);
  const [answer, setAnswer] = useState('');
  const [cacheResult, setCacheResult] = useState(null);
  const [loading, setLoading] = useState({ list: true });
  const [error, setError] = useState('');

  const selectedInquiry = useMemo(
    () => inquiries.find((item) => item.inquiryId === selectedId) || null,
    [inquiries, selectedId],
  );

  useEffect(() => {
    loadInquiries();
  }, []);

  useEffect(() => {
    if (!selectedInquiry) {
      setAnswer('');
      setCacheResult(null);
      return;
    }

    setAnswer(selectedInquiry.finalAnswer || selectedInquiry.aiDraft?.draftAnswer || '');
    setCacheResult(null);
  }, [selectedInquiry]);

  async function loadInquiries() {
    setError('');
    setLoading((current) => ({ ...current, list: true }));

    try {
      const data = await request('/admin/inquiries');
      setInquiries(data);
      setSelectedId((current) => current || data[0]?.inquiryId || null);
    } catch (err) {
      setError(`문의 목록을 불러오지 못했습니다. ${err.message}`);
    } finally {
      setLoading((current) => ({ ...current, list: false }));
    }
  }

  async function lookupCacheAnswer() {
    if (!selectedInquiry) return;

    setError('');
    setCacheResult(null);
    setLoading((current) => ({ ...current, cache: true }));

    try {
      const result = await request(`/admin/inquiries/${selectedInquiry.inquiryId}/cache-answer`, {
        method: 'POST',
      });
      setCacheResult(result);
      if (result.hit && result.answer) {
        setAnswer(result.answer);
      }
    } catch (err) {
      setError(`이전 답변 조회에 실패했습니다. ${err.message}`);
    } finally {
      setLoading((current) => ({ ...current, cache: false }));
    }
  }

  async function generateDraft() {
    if (!selectedInquiry) return;

    setError('');
    setLoading((current) => ({ ...current, draft: true }));

    try {
      const updated = await request(`/admin/inquiries/${selectedInquiry.inquiryId}/ai-draft`, {
        method: 'POST',
      });
      replaceInquiry(updated);
    } catch (err) {
      setError(`AI 답변 생성에 실패했습니다. ${err.message}`);
    } finally {
      setLoading((current) => ({ ...current, draft: false }));
    }
  }

  async function submitAnswer(event) {
    event.preventDefault();

    if (!selectedInquiry || !answer.trim()) {
      setError('저장할 답변을 입력해 주세요.');
      return;
    }

    setError('');
    setLoading((current) => ({ ...current, answer: true }));

    try {
      const updated = await request(`/admin/inquiries/${selectedInquiry.inquiryId}/answer`, {
        method: 'POST',
        body: JSON.stringify({ answer: answer.trim() }),
      });
      replaceInquiry(updated);
    } catch (err) {
      setError(`답변 저장에 실패했습니다. ${err.message}`);
    } finally {
      setLoading((current) => ({ ...current, answer: false }));
    }
  }

  function replaceInquiry(updated) {
    setInquiries((current) =>
      current.map((item) => (item.inquiryId === updated.inquiryId ? updated : item)),
    );
    setSelectedId(updated.inquiryId);
  }

  return (
    <section className="workspace">
      <aside className="sidebar" aria-label="답변 대기 문의">
        <div className="sidebar-header">
          <div>
            <p className="eyebrow">Admin</p>
            <h1>문의 처리</h1>
          </div>
          <button className="icon-button" type="button" onClick={loadInquiries} title="새로고침">
            ↻
          </button>
        </div>

        <div className="inquiry-list">
          {loading.list && <p className="empty-state">문의를 불러오는 중입니다.</p>}
          {!loading.list && inquiries.length === 0 && (
            <p className="empty-state">아직 등록된 문의가 없습니다.</p>
          )}
          {inquiries.map((item) => (
            <button
              className={`inquiry-item ${item.inquiryId === selectedId ? 'selected' : ''}`}
              key={item.inquiryId}
              type="button"
              onClick={() => setSelectedId(item.inquiryId)}
            >
              <span className={`status ${item.status.toLowerCase()}`}>
                {STATUS_LABELS[item.status] || item.status}
              </span>
              <strong>{item.title}</strong>
              <span>{item.author || '익명'} · {formatDate(item.createdAt)}</span>
            </button>
          ))}
        </div>
      </aside>

      <section className="detail-panel">
        {error && <div className="alert">{error}</div>}

        {!selectedInquiry ? (
          <div className="blank-detail">
            <p>왼쪽 목록에서 처리할 문의를 선택하세요.</p>
          </div>
        ) : (
          <>
            <div className="detail-header">
              <div>
                <span className={`status ${selectedInquiry.status.toLowerCase()}`}>
                  {STATUS_LABELS[selectedInquiry.status] || selectedInquiry.status}
                </span>
                <h2>{selectedInquiry.title}</h2>
                <p>
                  {selectedInquiry.author || '익명'} · 마지막 수정 {formatDate(selectedInquiry.updatedAt)}
                </p>
              </div>
              <div className="draft-actions">
                <button
                  className="secondary-button"
                  type="button"
                  onClick={lookupCacheAnswer}
                  disabled={loading.cache}
                >
                  {loading.cache ? '조회 중...' : '이전 답변 불러오기'}
                </button>
                <button
                  className="primary-button"
                  type="button"
                  onClick={generateDraft}
                  disabled={loading.draft}
                >
                  {loading.draft ? '생성 중...' : 'AI 답변 생성'}
                </button>
              </div>
            </div>

            <article className="question-box">
              <h3>문의 내용</h3>
              <p>{selectedInquiry.content}</p>
            </article>

            {cacheResult && <CacheResultPanel result={cacheResult} />}
            {selectedInquiry.aiDraft && <DraftPanel draft={selectedInquiry.aiDraft} />}

            <form className="answer-form" onSubmit={submitAnswer}>
              <label htmlFor="answer">최종 답변</label>
              <textarea
                id="answer"
                value={answer}
                onChange={(event) => setAnswer(event.target.value)}
                placeholder="이전 답변 또는 AI 초안을 검토한 뒤 최종 답변을 작성하세요."
                rows={12}
              />
              <div className="actions">
                <button className="primary-button" type="submit" disabled={loading.answer}>
                  {loading.answer ? '저장 중...' : '답변 저장'}
                </button>
              </div>
            </form>
          </>
        )}
      </section>
    </section>
  );
}

function CacheResultPanel({ result }) {
  return (
    <section className={`cache-box ${result.hit ? 'hit' : 'miss'}`}>
      <div>
        <span className="eyebrow">Cache DB</span>
        <h3>{result.hit ? '이전 답변을 찾았습니다.' : '일치하는 이전 답변이 없습니다.'}</h3>
      </div>
      <p>
        유사도 {Math.round(result.score * 100)}% · 기준 {Math.round(result.threshold * 100)}%
      </p>
      {result.hit && (
        <div className="cache-qa">
          <div>
            <span>지난 질문</span>
            <p>{result.question || result.title || '질문 정보 없음'}</p>
          </div>
          <div>
            <span>지난 답변</span>
            <p>{result.answer || '답변 정보 없음'}</p>
          </div>
        </div>
      )}
    </section>
  );
}

function DraftPanel({ draft }) {
  return (
    <section className="draft-box">
      <div className="draft-summary">
        <div>
          <span>예측 분류</span>
          <strong>{draft.predictedCategory}</strong>
        </div>
        <div>
          <span>신뢰도</span>
          <strong>{Math.round(draft.categoryScore * 100)}%</strong>
        </div>
        <div>
          <span>처리 상태</span>
          <strong>{draft.status}</strong>
        </div>
      </div>

      {draft.references.length > 0 && (
        <div className="references">
          <h3>참고 근거</h3>
          <ul>
            {draft.references.map((reference) => (
              <li key={`${reference.sourceType}-${reference.sourceId}`}>
                <span>{reference.sourceType}</span>
                <strong>{reference.title}</strong>
                <em>{Math.round(reference.score * 100)}%</em>
              </li>
            ))}
          </ul>
        </div>
      )}
    </section>
  );
}

export default App;
