# Student live-session posts (regular series format)

The owner's regular format for live sessions with IIM students, square 1080x1080
(earlier examples: Vidit Garg 6 Dec, Shreyansh 20 Dec; rebuilt as a template for Chayan, 27 Dec 2026).

Layout: light grey background, red dot + "EXCLUSIVE LIVE SESSION" and the purple "FOR IPM CAREERS STUDENTS" chip,
Fraunces title with yellow highlighter on the key words and one italic word, TODAY + big time on the left,
photo in a circle with a dashed ring, handwritten "Bring your doubts. Ask <name> live!" with an arrow,
purple bottom band with a yellow top line, name + college on the left, white IPM Careers logo on the right.
Always use this format for this series. No old-vs-new options needed.

Make one: copy `example.json`, change the fields, then
`node tools/make-session.mjs my-session.json /some/out/dir`
It writes the poster PNG and a WhatsApp group message.

Framing the photo: `circle` is {cx, cy, d} in poster pixels. `photo_size` and `photo_pos` are CSS
background-size / background-position values inside the circle (e.g. "1250px auto", "-375px -960px").

Rules: the photo file stays outside this repo. Write only the student's name and college
(never "IPM Careers alumnus"). No em dashes. Sessions are for enrolled students, so no selling on the poster.

Full-photo mode (keeps a campus sign or logo in the picture): add `"frame": {"x":640,"y":300,"w":390,"h":610}`
instead of `circle`, with `"photo_pos": "50% 0%"`, and move the note to the left
(`"note_at": {"x":330,"y":455}, "arrow_dx":150, "arrow_dy":120, "arrow_rot":-95`).
