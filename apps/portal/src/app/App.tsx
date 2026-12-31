import {
  Activity,
  Boxes,
  ChevronDown,
  CircleHelp,
  LayoutDashboard,
  Settings,
  ShieldCheck,
  Users,
  Workflow,
} from "lucide-react";

const navigation = [
  { label: "Overview", icon: LayoutDashboard, active: true },
  { label: "Agents", icon: Boxes },
  { label: "Executions", icon: Activity },
  { label: "Approvals", icon: ShieldCheck },
  { label: "Teams", icon: Users },
];

function App() {
  return (
    <div className="app-shell">
      <aside className="sidebar" aria-label="Main navigation">
        <div className="brand">
          <div className="brand-mark"><Workflow size={21} strokeWidth={2.3} /></div>
          <div className="brand-copy">
            <span className="brand-name">agent platform</span>
            <span className="brand-caption">ENTERPRISE WORKSPACE</span>
          </div>
        </div>

        <button className="workspace-switcher" type="button">
          <span className="workspace-avatar">AC</span>
          <span className="workspace-copy">
            <strong>Acme Corporation</strong>
            <small>Enterprise workspace</small>
          </span>
          <ChevronDown size={16} className="workspace-chevron" />
        </button>

        <div className="nav-section-label">WORKSPACE</div>
        <nav className="navigation">
          {navigation.map(({ label, icon: Icon, active }) => (
            <a
              className={`nav-item${active ? " active" : ""}`}
              href="#"
              key={label}
              aria-current={active ? "page" : undefined}
              onClick={(event) => event.preventDefault()}
            >
              <Icon size={18} strokeWidth={1.9} />
              <span>{label}</span>
            </a>
          ))}
        </nav>

        <div className="sidebar-spacer" />
        <div className="sidebar-divider" />
        <a className="nav-item utility-item" href="#" onClick={(event) => event.preventDefault()}>
          <Settings size={18} strokeWidth={1.9} />
          <span>Settings</span>
        </a>
        <a className="nav-item utility-item" href="#" onClick={(event) => event.preventDefault()}>
          <CircleHelp size={18} strokeWidth={1.9} />
          <span>Help & support</span>
        </a>

        <div className="profile">
          <div className="profile-avatar">MA</div>
          <div className="profile-copy">
            <strong>Workspace Admin</strong>
            <small>Platform administrator</small>
          </div>
          <span className="online-indicator" aria-label="Online" />
        </div>
      </aside>

      <main className="main-panel">
        <header className="topbar">
          <div className="breadcrumb">
            <span>Workspace</span>
            <span className="breadcrumb-separator">/</span>
            <strong>Overview</strong>
          </div>
          <div className="topbar-right">
            <span className="environment-pill"><span /> Development</span>
            <div className="topbar-avatar">MA</div>
          </div>
        </header>
        <section className="workspace-content" aria-label="Workspace content">
          {/* Intentionally empty: feature screens will be introduced incrementally. */}
        </section>
      </main>
    </div>
  );
}

export default App;
