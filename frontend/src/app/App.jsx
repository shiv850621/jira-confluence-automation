export function App() {
  return (
    <main className="app-shell">
      <header className="page-header">
        <p className="eyebrow">Delivery and operations</p>
        <h1>Weekly status report</h1>
      </header>
      <section className="empty-state" aria-labelledby="dashboard-heading">
        <h2 id="dashboard-heading">Report dashboard</h2>
        <p role="status">
          The web application scaffold is in place. Report generation and
          source integrations are not available yet.
        </p>
      </section>
    </main>
  );
}
