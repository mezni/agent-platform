import { useEffect, useState } from "react";
import { Activity, Bot, Boxes, CircleHelp, ClipboardCheck, KeyRound, LayoutDashboard, LogOut, Settings, ShieldCheck, Users } from "lucide-react";
import { identityApi, type ApiKey, type User } from "../features/identity/api";

const navigation = [
  { label: "Overview", icon: LayoutDashboard }, { label: "Agents", icon: Bot },
  { label: "Executions", icon: Activity }, { label: "Approvals", icon: ClipboardCheck },
  { label: "Teams", icon: Users }, { label: "Governance", icon: ShieldCheck },
];

function App() {
  const [user, setUser] = useState<User | null>(null);
  const [token, setToken] = useState<string | null>(null);
  const [email, setEmail] = useState("");
  const [displayName, setDisplayName] = useState("");
  const [password, setPassword] = useState("");
  const [registerMode, setRegisterMode] = useState(false);
  const [keys, setKeys] = useState<ApiKey[]>([]);
  const [keyName, setKeyName] = useState("VS Code workstation");
  const [newKey, setNewKey] = useState<string | null>(null);
  const [error, setError] = useState("");
  const [busy, setBusy] = useState(false);

  async function refreshKeys(accessToken: string) { setKeys(await identityApi.listKeys(accessToken)); }
  useEffect(() => {
    const saved = sessionStorage.getItem("agent-platform-token");
    if (saved) {
      setToken(saved);
      identityApi.listKeys(saved).then(setKeys).catch(() => { sessionStorage.removeItem("agent-platform-token"); setToken(null); });
      const cached = sessionStorage.getItem("agent-platform-user");
      if (cached) setUser(JSON.parse(cached) as User);
    }
  }, []);

  async function submitAuth(event: React.FormEvent) {
    event.preventDefault(); setError(""); setBusy(true);
    try {
      const result = registerMode
        ? await identityApi.register(email, displayName, password)
        : await identityApi.login(email, password);
      setToken(result.access_token); setUser(result.user);
      sessionStorage.setItem("agent-platform-token", result.access_token);
      sessionStorage.setItem("agent-platform-user", JSON.stringify(result.user));
      await refreshKeys(result.access_token);
    } catch (err) { setError(err instanceof Error ? err.message : "Authentication failed"); }
    finally { setBusy(false); }
  }

  async function addKey(event: React.FormEvent) {
    event.preventDefault(); if (!token) return;
    setError(""); setBusy(true);
    try { const result = await identityApi.createKey(token, keyName); setNewKey(result.api_key); await refreshKeys(token); }
    catch (err) { setError(err instanceof Error ? err.message : "Could not create API key"); }
    finally { setBusy(false); }
  }

  async function revoke(id: string) {
    if (!token || !window.confirm("Revoke this API key? This cannot be undone.")) return;
    try { await identityApi.revokeKey(token, id); await refreshKeys(token); }
    catch (err) { setError(err instanceof Error ? err.message : "Could not revoke API key"); }
  }

  function logout() {
    sessionStorage.removeItem("agent-platform-token"); sessionStorage.removeItem("agent-platform-user");
    setToken(null); setUser(null); setKeys([]); setNewKey(null);
  }

  if (!token || !user) return <main className="auth-screen"><form className="auth-card" onSubmit={submitAuth}>
    <div className="auth-brand"><div className="brand-mark"><Boxes size={22} /></div><div><b>Agent Platform</b><small>ENTERPRISE WORKSPACE</small></div></div>
    <h1>{registerMode ? "Create your account" : "Welcome back"}</h1><p>Sign in to manage your agent platform credentials.</p>
    {registerMode && <label>Display name<input required minLength={2} value={displayName} onChange={e => setDisplayName(e.target.value)} /></label>}
    <label>Email<input required type="email" autoComplete="email" value={email} onChange={e => setEmail(e.target.value)} /></label>
    <label>Password<input required type="password" minLength={registerMode ? 12 : undefined} autoComplete={registerMode ? "new-password" : "current-password"} value={password} onChange={e => setPassword(e.target.value)} /></label>
    {error && <div className="error-message">{error}</div>}
    <button className="primary-button" disabled={busy}>{busy ? "Please wait…" : registerMode ? "Create account" : "Sign in"}</button>
    <button type="button" className="link-button" onClick={() => { setRegisterMode(!registerMode); setError(""); }}>{registerMode ? "Already have an account? Sign in" : "Create a local demo account"}</button>
  </form></main>;

  return <div className="shell">
    <aside className="sidebar">
      <div className="brand"><div className="brand-mark"><Boxes size={21} /></div><div><div className="brand-name">Agent Platform</div><div className="brand-caption">ENTERPRISE WORKSPACE</div></div></div>
      <div className="workspace-switcher"><div className="workspace-avatar">AP</div><div className="workspace-copy"><strong>Agent Platform</strong><span>Development workspace</span></div><span className="switcher-chevron">⌄</span></div>
      <div className="nav-section-label">WORKSPACE</div><nav className="navigation" aria-label="Main navigation">{navigation.map(({ label, icon: Icon }, index) => <a className={`nav-item ${index === 0 ? "active" : ""}`} href="#" key={label}><Icon size={18} strokeWidth={1.8} /><span>{label}</span></a>)}</nav>
      <div className="sidebar-bottom"><a className="nav-item active" href="#identity"><KeyRound size={18} /><span>API keys</span></a><a className="nav-item" href="#"><Settings size={18} /><span>Settings</span></a><a className="nav-item" href="#"><CircleHelp size={18} /><span>Help & support</span></a>
        <div className="user-profile"><div className="user-avatar">{user.display_name.slice(0, 1).toUpperCase()}</div><div className="user-copy"><strong>{user.display_name}</strong><span>{user.email}</span></div><button className="logout-button" title="Sign out" onClick={logout}><LogOut size={16} /></button></div>
      </div>
    </aside>
    <main className="main-panel"><header className="topbar"><div className="breadcrumb">Workspace <span>/</span> API keys</div><div className="topbar-right"><span className="environment"><i /> Development</span><div className="topbar-avatar">{user.display_name.slice(0, 1).toUpperCase()}</div></div></header>
      <section className="content" id="identity"><div className="page-heading"><div><div className="eyebrow">DEVELOPER ACCESS</div><h1>Personal API keys</h1><p>Create credentials to connect VS Code to the Agent Platform MCP Gateway.</p></div></div>
        {error && <div className="error-message">{error}</div>}
        {newKey && <div className="key-reveal"><strong>Copy your API key now</strong><p>This value is shown only once. Store it in VS Code secret input; do not commit it to source control.</p><code>{newKey}</code><button className="secondary-button" onClick={() => navigator.clipboard.writeText(newKey)}>Copy key</button><button className="link-button" onClick={() => setNewKey(null)}>I have saved it</button></div>}
        <div className="identity-grid"><div className="panel"><div className="panel-title"><div className="panel-icon"><KeyRound size={18} /></div><div><h2>Create an API key</h2><p>Use a separate key for each client or workstation.</p></div></div><form className="key-form" onSubmit={addKey}><label>Key name<input value={keyName} onChange={e => setKeyName(e.target.value)} required minLength={2} maxLength={120} /></label><button className="primary-button" disabled={busy}>Generate API key</button></form></div>
          <div className="panel guide-panel"><h2>Connect from VS Code</h2><p>Configure the MCP server with your API key as a secret input.</p><code>http://localhost:8001/mcp</code><span className="status-note"><i /> MCP Gateway endpoint</span></div></div>
        <div className="panel keys-panel"><div className="list-heading"><div><h2>Your API keys</h2><p>Revoke a key immediately if it is no longer needed.</p></div><span className="count-pill">{keys.length} keys</span></div>
          {keys.length === 0 ? <div className="empty-state">No API keys created yet.</div> : <div className="key-list">{keys.map(key => <div className="key-row" key={key.id}><div className="key-symbol"><KeyRound size={17} /></div><div className="key-details"><strong>{key.name}</strong><span>{key.prefix}•••••••• · Created {new Date(key.created_at).toLocaleDateString()}</span></div><span className={`key-status ${key.revoked_at ? "revoked" : "active"}`}>{key.revoked_at ? "Revoked" : "Active"}</span>{!key.revoked_at && <button className="revoke-button" onClick={() => revoke(key.id)}>Revoke</button>}</div>)}</div>}
        </div>
      </section>
    </main>
  </div>;
}
export default App;
