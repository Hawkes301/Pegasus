import math
import pyscript
#Constants
ratioOfSpecificHeats = 1.4 # 𝛾 (gamma) 1.4 ish for air
specificGasConstant = 287 #J/kg*K for air
specificHeatCapacity = 1005 #J/kg*K (heat needed to raise 1kg of air by 1 K)
lowerHeatingValue = 43240000 #J/kg Energy released by burning 1 kg of Jet-A Kerosene

#Inputs-----------------------------------------------------
ambientStaticTemperature = 288 #K at sea level
ambientStaticPressure = 101325 #Pa at sea level
flightMachNumber = 0.3 #random for near sea level
airMassFlow = 5 #kg/s for low speed 196 max for pegasus engine


#Engine spec specifics
maxMassAirflow = 196 #kg/s according to specs
compressorPressureRatio = 15.5/1 #Pegasus 11-61 (Mk.107) ratio of pressure out/in
turbineInletTotalTemperature = 1700 #K Pegasus 11-61 roughly max turbine pressure after combustion

#Component efficiencies (0-1)
inletPressureRecovery = 0.98
compressorIsentropicEfficiency = 0.90
turbineIsentropicEfficiency = 0.90
combustionEfficiencey = 0.98
#-----------------------------------------------------------

#Calculations-----------------------------------------------
#Freestream totals
Tt0 = ambientStaticTemperature*(1+((ratioOfSpecificHeats-1)/2)*flightMachNumber**2)
Pt0 = ambientStaticPressure * (1 + 0.5*(ratioOfSpecificHeats-1)*flightMachNumber**2) ** (ratioOfSpecificHeats/(ratioOfSpecificHeats-1)) * inletPressureRecovery

#Compressor
Tt3s = Tt0 * compressorPressureRatio ** ((ratioOfSpecificHeats-1)/ratioOfSpecificHeats) # ideal temp rise
Tt3 = Tt0 + (Tt3s-Tt0)/compressorIsentropicEfficiency # actual temp rise
w_c = specificHeatCapacity * (Tt3-Tt0) # compressor work

#Combustor
q_in = specificHeatCapacity * (turbineInletTotalTemperature - Tt3) # heat required per kg of air
f = q_in/(combustionEfficiencey * lowerHeatingValue) # fuel-air-ratio
m_dot_fuel = f * airMassFlow # fuel flow

#Turbine (must balance compressor work)
deltaT_turbine = w_c/((1+f)*specificHeatCapacity) # temperature drop
Tt5 = turbineInletTotalTemperature - deltaT_turbine # turbine outlet temp
#Isentopic temp drop (for pressure ratio)
deltaT_isentropic = deltaT_turbine/turbineIsentropicEfficiency
Tt5s = turbineInletTotalTemperature - deltaT_isentropic
pi_t = (Tt5s/turbineInletTotalTemperature) ** (ratioOfSpecificHeats/(ratioOfSpecificHeats - 1)) # turbine pressure ratio

#Nozzle expansion
Pt5 = Pt0 * compressorPressureRatio * pi_t # approximate nozzle inlet total pressure
P_crit = Pt5 * (2/(ratioOfSpecificHeats+1))**(ratioOfSpecificHeats/(ratioOfSpecificHeats-1))

if ambientStaticPressure <= P_crit: # choked nozzle
    Te = (2/(ratioOfSpecificHeats+1)) * Tt5
    Ve = math.sqrt(ratioOfSpecificHeats*specificGasConstant*Te)#
else: # unchoked nozzle
    Te = Tt5 * (ambientStaticPressure/Pt5) ** ((ratioOfSpecificHeats-1)/ratioOfSpecificHeats)
    Ve = math.sqrt(2*specificHeatCapacity*(Tt5-Te))

#Thrust
a0 = math.sqrt(ratioOfSpecificHeats*specificGasConstant*ambientStaticTemperature)
V0 = flightMachNumber * a0
thrust = airMassFlow*(Ve-V0)+m_dot_fuel*Ve

#Results
print("Fuel-Air Ratio f =", f)
print("Fuel Flow (kg/s) =", m_dot_fuel)
print("Nozzle Exit Velocity Ve (m/s) =", Ve)
print("Freestream Velocity V0 (m/s) =", V0)
print("Thrust (N) =", thrust)