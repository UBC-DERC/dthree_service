INSERT INTO dairy.externaldatabases (externaldatabase, description, url, urlmask)
VALUES (%s, %s, %s, %s)
RETURNING externaldatabaseid;