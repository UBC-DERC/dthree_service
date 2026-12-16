INSERT INTO dairy.alternatecowentries (uniquecowid, alternatecadid, alternatelocalcowid, cowschemeid)
VALUES (%s, %s, %s, %s)
ON CONFLICT (uniquecowid, alternatecadid, alternatelocalcowid, cowschemeid) DO NOTHING;