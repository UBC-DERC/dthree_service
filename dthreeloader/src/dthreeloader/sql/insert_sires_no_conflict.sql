INSERT INTO dairy.sires(naab, name, registration, breed)
VALUES (%s, %s, %s, %s)
ON CONFLICT DO NOTHING;