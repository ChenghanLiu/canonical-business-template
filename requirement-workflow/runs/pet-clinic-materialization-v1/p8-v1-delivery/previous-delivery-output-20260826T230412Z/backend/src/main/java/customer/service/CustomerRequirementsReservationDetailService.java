package customer.service;

import customer.domain.CustomerRequirementsReservationDetail;
import customer.repository.CustomerRequirementsReservationDetailRepository;
import customer.security.CustomerRequirementsReservationDetailAuthorization;

public class CustomerRequirementsReservationDetailService {
    private final CustomerRequirementsReservationDetailRepository repository;
    private final CustomerRequirementsReservationDetailAuthorization authorization;
    public CustomerRequirementsReservationDetailService(CustomerRequirementsReservationDetailRepository repository, CustomerRequirementsReservationDetailAuthorization authorization) {
        this.repository = repository;
        this.authorization = authorization;
    }
    public CustomerRequirementsReservationDetail save(Long principalId, CustomerRequirementsReservationDetail value) {
        authorization.assertCanWrite(principalId, value);
        return repository.save(value);
    }
}
