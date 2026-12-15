"""Build the offline simulator and its hand-calculation companion."""
from pathlib import Path


def main() -> None:
    root = Path(__file__).resolve().parent
    template = (root / 'index.html').read_text(encoding='utf-8')
    stylesheet = (root / 'lesson.css').read_text(encoding='utf-8')
    script = (root / 'lesson.js').read_text(encoding='utf-8')
    style_tag = '<link rel="stylesheet" href="lesson.css">'
    script_tag = '<script src="lesson.js" defer></script>'
    assert template.count(style_tag) == template.count(script_tag) == 1
    assert '</script' not in script.lower()
    bundled = template.replace(style_tag, '<style>\n' + stylesheet + '\n</style>')
    bundled = bundled.replace(script_tag, '')
    bundled = bundled.replace('</body>', '<script>\n' + script + '\n</script>\n</body>')
    output = root / 'triangulation-lesson.html'
    output.write_text(bundled, encoding='utf-8')
    print(f'Built {output} ({output.stat().st_size:,} bytes)')
    simulator = (root / 'simulator.html').read_text(encoding='utf-8')
    placeholder = '<div data-math-lesson-placeholder></div>'
    assert simulator.count(placeholder) == 1
    simulator = simulator.replace(placeholder, (root/'math-lesson.html').read_text(encoding='utf-8'))
    simulator = simulator.replace('<link rel="stylesheet" href="simulator.css">', '<style>\n' + (root/'simulator.css').read_text(encoding='utf-8') + '\n</style>')
    simulator = simulator.replace('<link rel="stylesheet" href="math-lesson.css">', '<style>\n' + (root/'math-lesson.css').read_text(encoding='utf-8') + '\n</style>')
    scripts = []
    for name in ('lesson.js', 'simulation-model.js', 'calibration-io.js', 'simulator-render.js', 'math-lesson.js', 'simulator-ui.js'):
        tag = f'<script src="{name}" defer></script>'
        assert simulator.count(tag) == 1
        source = (root/name).read_text(encoding='utf-8')
        assert '</script' not in source.lower()
        simulator = simulator.replace(tag, '')
        scripts.append('<script>\n'+source+'\n</script>')
    simulator = simulator.replace('</body>', '\n'.join(scripts)+'\n</body>')
    output = root/'triangulation.html'
    output.write_text(simulator, encoding='utf-8')
    print(f'Built {output} ({output.stat().st_size:,} bytes)')


if __name__ == '__main__':
    main()
