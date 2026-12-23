export type Module = { id: string; slug: string; name: string; application: string; status: string };
export type ModulesResponse = { total_planned: number; total_registered: number; modules: Module[] };
export type HealthResponse = { status: string; database: string; version: string; environment: string };

