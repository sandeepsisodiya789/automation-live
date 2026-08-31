import { useState } from "react";
import axios from "axios";
import "./App.css";

function App() {
  const [target, setTarget] = useState("");
  const [loading, setLoading] = useState(false);
  const [result, setResult] = useState(null);
  const [error, setError] = useState("");

  const startRecon = async () => {
    if (!target.trim()) {
      setError("Enter a target first.");
      return;
    }

    setLoading(true);
    setError("");
    setResult(null);

    try {
      const response = await axios.post(
        "https://automation-live-api.onrender.com/scan/full",
        {
          target: target.trim()
        }
      );

   

      // Security headers for every live asset
      const recon = response.data.recon;

const liveAssets =
  recon?.results?.filter(
    (asset) => asset.live
  ) || [];

      const securityResults = await Promise.all(
        liveAssets.map(async (asset) => {
          try {
            const securityResponse = await axios.post(
              "https://automation-live-api.onrender.com/scan/security-headers",
              {
                target: asset.url
              }
            );

            return {
              domain: asset.domain,
              ...securityResponse.data
            };
          } catch {
            return {
              domain: asset.domain,
              error: "Security scan failed",
              present: 0,
              missing: 0,
              headers: []
            };
          }
        })
      );

      setResult({
  ...recon,
  security_headers: securityResults,
  findings: response.data.findings || {
    summary: {},
    items: []
  },
  vulnerabilities: response.data.vulnerabilities || []
});

    } catch (err) {
      setError(
        err.response?.data?.detail ||
        "Scan failed."
      );
    } finally {
      setLoading(false);
    }
  };

  const liveAssets =
    result?.results?.filter(
      (asset) => asset.live
    ) || [];

  const technologies = liveAssets.flatMap(
    (asset) =>
      (asset.technologies || []).map((tech) => ({
        ...tech,
        domain: asset.domain
      }))
  );

  const securityScans =
    result?.security_headers || [];

  return (
    <div className="app">

      <header>
        <div>
          <h1>⚡ Automation Live</h1>

          <p>
            Automated Web Security & Technology Intelligence
          </p>
        </div>

        <div className="online">
          ● ONLINE
        </div>
      </header>

      <main>

        <section className="scan-box">

          <h2>Target Reconnaissance</h2>

          <div className="input-row">

            <input
              value={target}
              onChange={(e) =>
                setTarget(e.target.value)
              }
              onKeyDown={(e) => {
                if (e.key === "Enter") {
                  startRecon();
                }
              }}
              placeholder="example.com"
            />

            <button
              onClick={startRecon}
              disabled={loading}
            >
              {loading
                ? "SCANNING..."
                : "START RECON"}
            </button>

          </div>

          {error && (
            <div className="error">
              {error}
            </div>
          )}

        </section>

        {loading && (
          <section className="loading">

            <div className="spinner"></div>

            <p>
              Discovering assets, technologies and
              security headers...
            </p>

          </section>
        )}

        {result && !loading && (
          <>

            {/* =========================
                SUMMARY
            ========================== */}

            <section className="stats">

              <div className="card">
                <span>Total Assets</span>
                <strong>
                  {result.total_domains}
                </strong>
              </div>

              <div className="card">
                <span>Live Assets</span>
                <strong className="green">
                  {result.live_domains}
                </strong>
              </div>

              <div className="card">
                <span>Dead Assets</span>
                <strong className="red">
                  {result.dead_domains}
                </strong>
              </div>

              <div className="card">
                <span>Wildcard DNS</span>
                <strong>
                  {result.wildcard_dns?.skipped
                    ? "N/A"
                    : result.wildcard_dns?.enabled
                    ? "YES"
                    : "NO"}
                </strong>
              </div>

            </section>


            {/* =========================
                LIVE ASSETS
            ========================== */}

            <section className="panel">

              <div className="panel-title">

                <h2>Live Assets</h2>

                <span>
                  {liveAssets.length} discovered
                </span>

              </div>

              <div className="asset-table">

                <div className="table-head">
                  <span>Domain</span>
                  <span>Status</span>
                  <span>URL</span>
                </div>

                {liveAssets.map(
                  (asset, index) => (

                    <div
                      className="asset-row"
                      key={index}
                    >

                      <strong>
                        {asset.domain}
                      </strong>

                      <span className="status-code">
                        {asset.status_code}
                      </span>

                      <span className="url">
                        {asset.url}
                      </span>

                    </div>

                  )
                )}

              </div>

            </section>


            {/* =========================
                TECHNOLOGY
            ========================== */}

            <section className="panel">

              <div className="panel-title">

                <h2>
                  Technology Intelligence
                </h2>

                <span>
                  {technologies.length} detected
                </span>

              </div>

              {technologies.length === 0 ? (

                <p className="muted">
                  No technology fingerprints detected.
                </p>

              ) : (

                <div className="tech-table">

                  <div className="table-head">
                    <span>Technology</span>
                    <span>Version</span>
                    <span>Category</span>
                    <span>Confidence</span>
                  </div>

                  {technologies.map(
                    (tech, index) => (

                      <div
                        className="tech-row"
                        key={index}
                      >

                        <div>

                          <strong>
                            {tech.name}
                          </strong>

                          <small>
                            {tech.domain}
                          </small>

                        </div>

                        <strong>
                          {tech.version}
                        </strong>

                        <span>
                          {tech.category}
                        </span>

                        <span className="confidence">
                          {tech.confidence}
                        </span>

                      </div>

                    )
                  )}

                </div>

              )}

            </section>


            {/* =========================
                SECURITY HEADERS
            ========================== */}
{/* =========================
    VULNERABILITY INTELLIGENCE
========================== */}

<section className="panel">

  <div className="panel-title">

    <h2>
      Vulnerability Intelligence
    </h2>

    <span>
      NVD-based analysis
    </span>

  </div>

  {(!result.vulnerabilities ||
    result.vulnerabilities.length === 0) ? (

    <p className="muted">
      No vulnerability intelligence available.
    </p>

  ) : (

    <div className="vulnerability-list">

      {result.vulnerabilities.map(
        (item, index) => (

          <div
            className="vulnerability-tech"
            key={index}
          >

            <div className="vulnerability-tech-header">

              <div>

                <strong>
                  {item.technology}
                </strong>

                <small>
                  Version {item.version}
                </small>

              </div>

              <span className="cve-count">
                {item.cves?.length || 0} CVEs
              </span>

            </div>

            {item.cves?.length === 0 ? (

              <p className="vulnerability-none">
                No potentially affected CVEs identified.
              </p>

            ) : (

              <div className="cve-list">

                {item.cves.map(
                  (cve, cveIndex) => (

                    <div
                      className="cve-row"
                      key={cveIndex}
                    >

                      <div className="cve-main">

                        <strong>
                          {cve.id}
                        </strong>

                        <span>
                          {cve.description}
                        </span>

                      </div>

                      <div className="cve-meta">

                        <span
                          className={
                            `severity ${
                              cve.severity?.toLowerCase() ||
                              "unknown"
                            }`
                          }
                        >
                          {cve.severity}
                        </span>

                        {cve.score !== null &&
                          cve.score !== undefined && (
                            <small>
                              CVSS {cve.score}
                            </small>
                          )}

                        <small>
                          {cve.status ||
                            "Potentially Affected"}
                        </small>

                      </div>

                    </div>

                  )
                )}

              </div>

            )}

          </div>

        )
      )}

    </div>

  )}

</section> 

{/* =========================
    SECURITY FINDINGS
========================== */}

<section className="panel">

  <div className="panel-title">
    <h2>Security Findings</h2>

    <span>
      {result.findings?.summary?.total || 0} findings
    </span>
  </div>

  <div className="finding-summary">

    <div className="finding-card critical">
      <span>Critical</span>
      <strong>
        {result.findings?.summary?.critical || 0}
      </strong>
    </div>

    <div className="finding-card high">
      <span>High</span>
      <strong>
        {result.findings?.summary?.high || 0}
      </strong>
    </div>

    <div className="finding-card medium">
      <span>Medium</span>
      <strong>
        {result.findings?.summary?.medium || 0}
      </strong>
    </div>

    <div className="finding-card low">
      <span>Low</span>
      <strong>
        {result.findings?.summary?.low || 0}
      </strong>
    </div>

  </div>

  <div className="findings-list">

    {result.findings?.items?.length === 0 ? (

      <p className="muted">
        No security findings detected.
      </p>

    ) : (

      result.findings?.items?.map(
        (finding, index) => (

          <div
            className="finding-row"
            key={index}
          >

            <div className="finding-main">

              <strong>
                {finding.title}
              </strong>

              <small>
                {finding.domain}
              </small>

              <p>
                {finding.description}
              </p>

            </div>

            <div className="finding-meta">

              <span
                className={
                  `severity ${finding.severity.toLowerCase()}`
                }
              >
                {finding.severity}
              </span>

              <small>
                {finding.type}
              </small>

            </div>

          </div>

        )
      )

    )}

  </div>

</section>

            <section className="panel">

              <div className="panel-title">

                <h2>
                  Security Headers
                </h2>

                <span>
                  {securityScans.length} assets scanned
                </span>

              </div>

              {securityScans.map(
                (scan, scanIndex) => (

                  <div
                    className="security-block"
                    key={scanIndex}
                  >

                    <div className="security-domain">
                      <strong>
                        {scan.domain}
                      </strong>

                      <span>
                        {scan.present} present /{" "}
                        {scan.missing} missing
                      </span>
                    </div>

                    <div className="security-list">

                      {scan.headers?.map(
                        (header, index) => (

                          <div
                            className="security-row"
                            key={index}
                          >

                            <span>
                              {header.header}
                            </span>

                            {header.present ? (

                              <b className="present">
                                ✓ Present
                              </b>

                            ) : (

                              <b className="missing">
                                ✗ Missing
                              </b>

                            )}

                          </div>

                        )
                      )}

                    </div>

                  </div>

                )
              )}

            </section>

          </>
        )}

      </main>

    </div>
  );
}

export default App;
