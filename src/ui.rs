//! Drawing helpers shared by the screens.

/// Corner points of a pentagon as an SVG `points` value. `values` scale each corner from the
/// centre (0–1), in sphere order, the first corner at the top.
pub fn pentagon(cx: f64, cy: f64, radius: f64, values: [f64; 5]) -> String {
    corners(cx, cy, radius, values)
        .iter()
        .map(|(x, y)| format!("{x:.1},{y:.1}"))
        .collect::<Vec<_>>()
        .join(" ")
}

pub fn corners(cx: f64, cy: f64, radius: f64, values: [f64; 5]) -> [(f64, f64); 5] {
    let mut points = [(0.0, 0.0); 5];
    for (i, value) in values.iter().enumerate() {
        let angle = (-90.0 + 72.0 * i as f64).to_radians();
        points[i] = (cx + radius * value * angle.cos(), cy + radius * value * angle.sin());
    }
    points
}

/// How far a corner of the balance pentagon sits from the centre for this much XP. An empty
/// sphere keeps a small stub so the shape never collapses to a line.
pub fn balance(xp: i64, full: i64) -> f64 {
    0.16 + 0.84 * (xp as f64 / full as f64).clamp(0.0, 1.0)
}
