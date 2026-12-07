package customer

// Service is the customer service.
type Service struct {
	repo *Repository
}

func NewService(repo *Repository) *Service { return &Service{repo: repo} }

func (s *Service) GetCustomer(id int64) (Customer, error) {
	return s.repo.FindByID(id)
}

func (s *Service) SaveCustomer(c Customer) error {
	return s.repo.Save(c)
}

func (s *Service) DeleteCustomer(id int64) error {
	return s.repo.Delete(id)
}

func (s *Service) UpgradeCustomer(id int64) error {
	c, err := s.repo.FindByID(id)
	if err != nil {
		return err
	}
	if c.Tier == "gold" {
		return nil
	}
	c.Tier = "gold"
	return s.repo.Save(c)
}
