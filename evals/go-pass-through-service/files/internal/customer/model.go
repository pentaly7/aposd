package customer

// Customer is a row of the customers table.
type Customer struct {
	ID    int64
	Name  string
	Email string
	Tier  string
}
