<?php
namespace TenWebOptimizer {
    class OptimizerAdmin {
        static function clear_cache($critical, $all) {
            $new = is_file(getenv('THEME_PATH') . '/added.txt');
            if ($new && is_file(__DIR__ . '/fail-cache')) { return false; }
            file_put_contents(__DIR__ . '/refreshed', $new ? 'new' : 'old');
            return !$critical && $all;
        }
    }
}
namespace {
    if (PHP_SAPI !== 'cli') { exit; }
    unset($theme);
    function get_option($name) { return is_file(__DIR__ . '/wrong') ? 'https://example.org' : 'https://codalanguez.com'; }
    function untrailingslashit($value) { return rtrim($value, '/'); }
    function get_template_directory() { return __DIR__ . '/wp-content/themes/haunted-tech-wptheme-main'; }
    function get_template() { return 'haunted-tech-wptheme-main'; }
    function get_stylesheet() { return get_template(); }
    function is_multisite() { return false; }
    function wp_clean_themes_cache() {}
}
