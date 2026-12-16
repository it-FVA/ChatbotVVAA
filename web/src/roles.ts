// (16/12, Franco) Cómo se muestra cada rol. La clave interna sigue siendo la de la API (api/cuentas.py, ROLES = creador, aprobador, admin)
// y no cambia en Supabase: lo único que cambia es el texto. «aprobador» se ve como «supervisor» (la sección y el botón «Aprobación» se
// siguen llamando así). Lo usan la barra, Administración → Usuarios y Lista blanca y Mi cuenta.
export const ROLES = ["creador", "aprobador", "admin"] as const;

export const ROL_TEXTO: Record<string, string> = { creador: "creador de contenido", aprobador: "supervisor", admin: "admin" };

/** El texto visible de un rol: acepta la clave («aprobador») o el nombre que manda la API en `yo.rol.nombre`. */
export function nombreRol(clave: string | null | undefined): string {
  if (!clave) return ROL_TEXTO.creador;
  return ROL_TEXTO[clave] ?? clave;
}
