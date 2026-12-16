import { Navigate, useLocation } from "react-router-dom";

// (8/11, Franco) Métricas se mudó de Administración a Gestión: los links viejos (y el regreso de WordPress.com con ?wordpress=…) siguen andando.
// (16/12, Franco) Ahora vive en /metricas, entrada propia de Gestión: acá llegan /administracion/metricas y /aprobacion/metricas.
export default function RedirigeMetricas() {
  const { search } = useLocation();
  return <Navigate to={`/metricas${search}`} replace />;
}
