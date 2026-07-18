package com.divija.ai_shortage_prediction_system.service;

import com.divija.ai_shortage_prediction_system.entity.District;
import com.divija.ai_shortage_prediction_system.repository.DistrictRepository;
import org.springframework.beans.factory.annotation.Autowired;
import org.springframework.stereotype.Service;

import java.util.List;
import java.util.Optional;

@Service
public class DistrictService {

    @Autowired
    private DistrictRepository districtRepository;

    public District addDistrict(District district) {
        return districtRepository.save(district);
    }

    public List<District> getAllDistricts() {
        return districtRepository.findAll();
    }

    public Optional<District> getDistrictById(Long id) {
        return districtRepository.findById(id);
    }

    public List<District> getDistrictsByState(Long stateId) {
        return districtRepository.findByStateId(stateId);
    }

    public void deleteDistrict(Long id) {
        districtRepository.deleteById(id);
    }
}