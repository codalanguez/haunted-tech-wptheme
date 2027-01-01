<?php
// Run from the private staging directory, independently of the release files.
if (PHP_SAPI !== 'cli') { http_response_code(403); exit; }
define('HT_DEPLOY_DIR', getenv('THEME_PATH'));
define('HT_DEPLOY_SLUG', 'haunted-tech-wptheme-main');
if (!HT_DEPLOY_DIR || realpath(HT_DEPLOY_DIR) !== HT_DEPLOY_DIR
    || basename(HT_DEPLOY_DIR) !== HT_DEPLOY_SLUG) {
    throw new RuntimeException('Invalid deployment directory');
}
$_SERVER['HTTP_HOST'] = 'codalanguez.com';
$_SERVER['HTTPS'] = 'on';
$_SERVER['SERVER_PORT'] = '443';
$_SERVER['REQUEST_URI'] = '/';
require dirname(HT_DEPLOY_DIR, 3) . '/wp-load.php';
if (untrailingslashit(get_option('home')) !== 'https://codalanguez.com'
    || get_stylesheet() !== HT_DEPLOY_SLUG || get_template() !== HT_DEPLOY_SLUG
    || realpath(get_template_directory()) !== HT_DEPLOY_DIR || is_multisite()) {
    throw new RuntimeException('Unexpected WordPress site or active theme');
}
if (!is_callable(['\\TenWebOptimizer\\OptimizerAdmin', 'clear_cache'])) {
    throw new RuntimeException('10Web cache API unavailable');
}
if ($argv[1] === 'refresh') {
    wp_clean_themes_cache();
    if (!\TenWebOptimizer\OptimizerAdmin::clear_cache(false, true)) {
        throw new RuntimeException('10Web cache refresh failed');
    }
    echo "Refreshed 10Web cache\n";
}
echo "Verified codalanguez.com and active Haunted Tech theme\n";
