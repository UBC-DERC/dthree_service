INSERT INTO dairy.externaldatabases (externaldatabase, description, url, urlmask)
VALUES (%s, %s, %s, %s)
ON CONFLICT (externaldatabase) DO UPDATE SET externaldatabase = EXCLUDED.externaldatabase
RETURNING externaldatabaseid;