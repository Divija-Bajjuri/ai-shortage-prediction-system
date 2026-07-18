package com.divija.ai_shortage_prediction_system.service;

import com.divija.ai_shortage_prediction_system.entity.DemandHistory;
import com.divija.ai_shortage_prediction_system.repository.DemandHistoryRepository;
import org.springframework.beans.factory.annotation.Autowired;
import org.springframework.stereotype.Service;

import java.time.LocalDate;
import java.util.List;
import java.util.Optional;

@Service
public class DemandHistoryService {

    @Autowired
    private DemandHistoryRepository repository;

    public DemandHistory addDemandHistory(DemandHistory demandHistory) {
        return repository.save(demandHistory);
    }

    public List<DemandHistory> getAllDemandHistory() {
        return repository.findAll();
    }

    public Optional<DemandHistory> getDemandHistoryById(Long id) {
        return repository.findById(id);
    }

    public List<DemandHistory> getDemandHistoryByCommodity(Long commodityId) {
        return repository.findByCommodityId(commodityId);
    }

    public List<DemandHistory> getDemandHistoryByState(Long stateId) {
        return repository.findByStateId(stateId);
    }

    public List<DemandHistory> getDemandHistoryByDistrict(Long districtId) {
        return repository.findByDistrictId(districtId);
    }

    public List<DemandHistory> getDemandHistoryByDate(LocalDate date) {
        return repository.findByRecordedDate(date);
    }

    public List<DemandHistory> getDemandHistoryByCommodityAndState(Long commodityId, Long stateId) {
        return repository.findByCommodityIdAndStateId(commodityId, stateId);
    }

    public DemandHistory updateDemandHistory(Long id, DemandHistory updatedDemandHistory) {

        Optional<DemandHistory> existing = repository.findById(id);

        if (existing.isPresent()) {

            DemandHistory demandHistory = existing.get();

            demandHistory.setCommodity(updatedDemandHistory.getCommodity());
            demandHistory.setState(updatedDemandHistory.getState());
            demandHistory.setDistrict(updatedDemandHistory.getDistrict());
            demandHistory.setDemand(updatedDemandHistory.getDemand());
            demandHistory.setUnit(updatedDemandHistory.getUnit());
            demandHistory.setRecordedDate(updatedDemandHistory.getRecordedDate());

            return repository.save(demandHistory);
        }

        return null;
    }

    public void deleteDemandHistory(Long id) {
        repository.deleteById(id);
    }
}