package customer.repository;

import customer.domain.Reservation;
import java.util.List;
import java.util.Optional;

public interface ReservationRepository {
    Optional<Reservation> findById(Long id);
    List<Reservation> findVisibleToPrincipal(Long principalId, String scope);
    Reservation save(Reservation value);
}
