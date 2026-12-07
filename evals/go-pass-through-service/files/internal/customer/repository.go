package customer

import "database/sql"

// Repository reads and writes customers in the customers table.
type Repository struct {
	db *sql.DB
}

// NewRepository returns a Repository backed by db.
func NewRepository(db *sql.DB) *Repository { return &Repository{db: db} }

// FindByID returns the customer with the given id, or sql.ErrNoRows.
func (r *Repository) FindByID(id int64) (Customer, error) {
	var c Customer
	err := r.db.QueryRow("SELECT id, name, email, tier FROM customers WHERE id = ?", id).
		Scan(&c.ID, &c.Name, &c.Email, &c.Tier)
	return c, err
}

// Save inserts or updates c.
func (r *Repository) Save(c Customer) error {
	_, err := r.db.Exec("REPLACE INTO customers (id, name, email, tier) VALUES (?, ?, ?, ?)", c.ID, c.Name, c.Email, c.Tier)
	return err
}

// Delete removes the customer with the given id.
func (r *Repository) Delete(id int64) error {
	_, err := r.db.Exec("DELETE FROM customers WHERE id = ?", id)
	return err
}
