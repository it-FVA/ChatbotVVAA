<?php
/**
 * Sitemap limpio para viviragradecidos.org (9/12/2026, auditoría SEO).
 * Saca del sitemap del core de WordPress (wp-sitemap.xml): el archivo de usuarios (la cuenta técnica),
 * las etiquetas y el formato de entrada. Las categorías con una sola entrada quedan fuera también.
 * Se pega como fragmento PHP en el plugin Code Snippets, activo en todo el sitio. Reversible: desactivar el fragmento.
 */
add_filter( 'wp_sitemaps_add_provider', function ( $provider, $name ) {
    return $name === 'users' ? false : $provider;
}, 10, 2 );

add_filter( 'wp_sitemaps_taxonomies', function ( $taxonomies ) {
    unset( $taxonomies['post_tag'], $taxonomies['post_format'] );
    return $taxonomies;
} );

add_filter( 'wp_sitemaps_taxonomies_query_args', function ( $args, $taxonomy ) {
    if ( $taxonomy === 'category' ) {
        // solo categorías con al menos 2 entradas publicadas
        $args['hide_empty'] = true;
        $args['number']     = 0;
    }
    return $args;
}, 10, 2 );

add_filter( 'wp_sitemaps_taxonomies_entry', function ( $entry, $term, $taxonomy ) {
    if ( $taxonomy === 'category' && is_object( $term ) && (int) $term->count < 2 ) {
        return false;
    }
    return $entry;
}, 10, 3 );
