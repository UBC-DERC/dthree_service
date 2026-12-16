INSERT INTO dairy.sires (sireid, validreference, naab, breed, name, registration)
SELECT id, id, %s, %s, %s, %s
FROM (SELECT uuidv7() AS id) AS new
ON CONFLICT (naab, name, registration) DO NOTHING;