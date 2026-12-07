---
title: "cowevents table"
description: "The primary table for storing records about an individual cow's events. We are modeling this table after the [schema:Event](https://schema.org/Event) data mo..."
---

# cowevents
Description:

**The primary table for storing records about an individual cow's events. We are modeling this table after the [schema:Event](https://schema.org/Event) data model to some degree, for broader compatibility.**

## Columns

|     name     |    type   |                                                                                                                                                              comment                                                                                                                                                              |
|--------------|-----------|-----------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------|
| *coweventid* |    uuid   |                                                                                                             The internal primary key for cow events. This is a unique identifier for each event that occurs for a cow.                                                                                                            |
|    *cadid*   |    text   |                                                                                                               This is the unique identifier given to the cow by the Canadian Government that conforms to ISO 11784.                                                                                                               |
|   *eventid*  |    uuid   |                                                                                            The primary key for the dairyevents table. This is a unique identifier for each event, and is used to link to other tables in the database.                                                                                            |
|  *eventdate* |    date   |                                                                                                              The date that the event occurred. This is typically the date that the event was recorded in the system.                                                                                                              |
| *datecreated*|timestamptz|                                 The date this entry was created. This field is used for the purposes of tracking changes across the database, and supporting reproducibility of data and data models, by allowing users to "roll back" or search for the impacts of new changes or data additions.                                |
|*datemodified*|timestamptz|The date of the most recent record modification. This column does not identify how the record was changed, although this should be a central element of the data model. At present we are implementing the toolset, and providing the opportunity to see that a record was modified, not neccessarily how that record was modified.|
|*supercededby*|    uuid   |                                                                                            The internal primary key for the row or item that supercedes this row. This unique identifier must be constrained by a record in this table.                                                                                           |

## Constraints

This table has no constraints

## Indexes

This table has no index

## Relationships

**References**

None.

**Referenced By**

None.
