import type { ReactNode } from "react";
import Cabecera from "../../componentes/Cabecera";
import SinAcceso from "../../componentes/SinAcceso";
import { useSesion } from "../../App";
import "../../admin.css";

// (16/12, Franco) Métricas y Plantillas salieron de adentro de Aprobación y son entradas propias de «Gestión» (/metricas, /plantillas).
// Este es el marco común: cabecera con el «¿Cómo se usa?», mismo ancho que Aprobación y Administración (clase admin) y el mismo control
// de acceso que tenían adentro de Aprobación (quienes aprueban; un admin también aprueba).
interface Props {
  titulo: string;
  subtitulo: string;
  /** Nombre de la pantalla en el registro de ayuda (definirAyuda). */
  ayuda: string;
  children: ReactNode;
}

export default function PaginaGestion({ titulo, subtitulo, ayuda, children }: Props) {
  const { yo } = useSesion();
  if (!yo?.rol.aprueba && !yo?.rol.admin) return <SinAcceso seccion={titulo} para="quienes supervisan y publican" />;
  return (
    <div className={"pagina admin gestion-" + ayuda}>
      <Cabecera titulo={titulo} subtitulo={subtitulo} ayuda={ayuda} />
      <div className="admin-contenido">{children}</div>
    </div>
  );
}
