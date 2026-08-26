package customer.repository;

import customer.domain.CustomerRequirementsReservationDetail;
import java.util.List;
import java.util.Optional;

public interface CustomerRequirementsReservationDetailRepository {
    Optional<CustomerRequirementsReservationDetail> findById(Long id);
    List<CustomerRequirementsReservationDetail> findVisibleToPrincipal(Long principalId, String scope);
    CustomerRequirementsReservationDetail save(CustomerRequirementsReservationDetail value);
}
