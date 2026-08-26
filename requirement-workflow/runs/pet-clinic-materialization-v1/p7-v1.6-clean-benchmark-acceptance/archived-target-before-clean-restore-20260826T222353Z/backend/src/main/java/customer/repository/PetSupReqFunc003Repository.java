package customer.repository;

import customer.domain.PetSupReqFunc003;
import java.util.List;
import java.util.Optional;

public interface PetSupReqFunc003Repository {
    Optional<PetSupReqFunc003> findById(Long id);
    List<PetSupReqFunc003> findVisibleToPrincipal(Long principalId, String scope);
    PetSupReqFunc003 save(PetSupReqFunc003 value);
}
