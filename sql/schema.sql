-- Containers that become empty after an import delivery
CREATE TABLE containers (
    container_no   TEXT PRIMARY KEY,
    type           TEXT NOT NULL,          -- e.g. 20GP, 40GP, 40HC
    city           TEXT NOT NULL,          -- where the container becomes empty
    empty_date     DATE NOT NULL,          -- day the unloading is finished
    home_depot     TEXT NOT NULL           -- where it would go back empty
);

-- Vendors who regularly need containers for exports
CREATE TABLE vendors (
    vendor_id  TEXT PRIMARY KEY,
    name       TEXT NOT NULL,
    email      TEXT NOT NULL,
    city       TEXT NOT NULL
);

-- Open requests: "I need a container of this type in this time window"
CREATE TABLE requests (
    request_id     TEXT PRIMARY KEY,
    vendor_id      TEXT NOT NULL REFERENCES vendors(vendor_id),
    type           TEXT NOT NULL,
    city           TEXT NOT NULL,
    earliest_date  DATE NOT NULL,
    latest_date    DATE NOT NULL
);
