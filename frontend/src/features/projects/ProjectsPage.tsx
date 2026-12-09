import { useEffect, useState } from "react";
import { useNavigate } from "react-router-dom";
import { projectsApi, presetsApi, type StudioProject, type ProjectVersion } from "./api";

export default function ProjectsPage() {
  const navigate = useNavigate();
  const [projects, setProjects] = useState<StudioProject[]>([]);
  const [presets, setPresets] = useState<Array<{ id: number; name: string; model_id: string }>>([]);
  const [versions, setVersions] = useState<ProjectVersion[]>([]);
  const [selectedId, setSelectedId] = useState<number | null>(null);
  const [error, setError] = useState<string | null>(null);

  async function load() {
    try {
      const [projectResponse, presetResponse] = await Promise.all([projectsApi.list(), presetsApi.list()]);
      setProjects(projectResponse.projects);
      setPresets(presetResponse.presets.map((preset) => ({ id: preset.id, name: preset.name, model_id: preset.model_id })));
      setError(null);
    } catch (cause) {
      setError(cause instanceof Error ? cause.message : "Não foi possível carregar sua biblioteca.");
    }
  }

  useEffect(() => { void load(); }, []);

  async function duplicateProject(projectId: number) {
    await projectsApi.duplicate(projectId);
    await load();
  }

  async function removeProject(projectId: number) {
    await projectsApi.remove(projectId);
    if (selectedId === projectId) setSelectedId(null);
    await load();
  }

  async function openVersions(projectId: number) {
    setSelectedId(projectId);
    const response = await projectsApi.versions(projectId);
    setVersions(response.versions);
  }

  async function restoreVersion(projectId: number, version: number) {
    await projectsApi.restore(projectId, version);
    await openVersions(projectId);
  }

  return (
    <main className="library-page">
      <header className="library-header">
        <div>
          <span className="viewer-section-label">BIBLIOTECA PESSOAL</span>
          <h1>Meus Projetos</h1>
        </div>
        <button type="button" className="button-primary" onClick={() => navigate("/studio/viewer")}>Novo no visualizador</button>
      </header>
      {error && <p className="viewer-inline-warning" role="alert">{error}</p>}
      <section className="library-grid">
        <div className="library-column">
          <h2>Projetos</h2>
          {projects.map((project) => (
            <article className="library-card" key={project.id}>
              <strong>{project.name}</strong>
              <span>{project.model_id}</span>
              <div>
                <button type="button" onClick={() => void openVersions(project.id)}>Versões</button>
                <button type="button" onClick={() => void duplicateProject(project.id)}>Duplicar</button>
                <button type="button" onClick={() => void removeProject(project.id)}>Excluir</button>
                <button type="button" onClick={() => navigate(`/studio/viewer?project=${project.id}`)}>Abrir</button>
              </div>
            </article>
          ))}
          {projects.length === 0 && <p>Nenhum projeto salvo.</p>}
        </div>
        <div className="library-column">
          <h2>Meus Presets</h2>
          {presets.map((preset) => (
            <article className="library-card" key={preset.id}>
              <strong>{preset.name}</strong>
              <span>{preset.model_id}</span>
            </article>
          ))}
          {presets.length === 0 && <p>Nenhum preset salvo.</p>}
        </div>
      </section>
      {selectedId !== null && (
        <section className="library-versions">
          <h2>Histórico de versões</h2>
          {versions.map((item) => (
            <article key={item.id}>
              <strong>Versão {item.version}</strong>
              <span>{item.created_at}</span>
              <button type="button" onClick={() => void restoreVersion(selectedId, item.version)}>Restaurar</button>
            </article>
          ))}
        </section>
      )}
    </main>
  );
}
